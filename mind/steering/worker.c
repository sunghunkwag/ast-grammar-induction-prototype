#include "box.h"
#include "replay.h"
#include "steer.h"
#include <errno.h>
#include <stddef.h>
#include <string.h>
#include <unistd.h>
#ifdef POOLED
#include "pool.h"
#ifdef RATE
#include "rate.h"
#define VERSION 3
#else
#define VERSION 2
#endif
#else
#define VERSION 1
#endif

typedef struct { Trace trace; Search resident; } Local;
typedef struct {
    uint32_t version, reserved;
    Mind m;
    Local local[WORLDS];
    Search publisher[LINES];
#ifdef POOLED
    Pool pool;
#ifdef RATE
    Ranking ranking;
    Rates rates[WORLDS];
#endif
#endif
} Study;
_Static_assert(sizeof(Study)+8 < 16*1024*1024, "snapshot ceiling");
_Static_assert(sizeof(Audit)==7*8, "audit wire");

static Study state, save;
static Tick tick;
static Frame f;
static Predictions live[1+LINES];
static Replay replay;
static Trace test_trace;
#ifdef RATE
static Rates test_rates;
#endif
static Search arms[ARMS];
static Predictions trial[ARMS];
static const unsigned active[]={ALL,SCRATCH,FROZEN,SWAP,RESET,UNGATED};
static const unsigned modes[ARMS]={LIVE,FIXED,FIXED,FIXED,LIVE,0,0,0,OPEN};

static void io(void *data, size_t n, int out)
{
    unsigned char *p=data;
    while (n) {
        ssize_t x=out ? write(1,p,n) : read(0,p,n);
        if (x<0 && errno==EINTR) continue;
        if (x<=0) _exit(2);
        p+=x;
        n-=x;
    }
}
#define READ(a) io(&(a),sizeof(a),0)
#define SEND(a) io(&(a),sizeof(a),1)
#define EACH for (unsigned i=0;i<sizeof active/sizeof *active;i++)

/* Detect accidental checkpoint damage. Only resume trusted local checkpoints. */
static uint64_t checksum(void)
{
    const unsigned char *p=(const unsigned char *)&state;
    uint64_t x=14695981039346656037ULL;
    for (size_t i=0;i<sizeof state;i++) x=(x^p[i])*1099511628211ULL;
    return x;
}

static Policy published(const Study *src, unsigned line)
{
    Policy p=src->publisher[line].parent;
#ifdef POOLED
    p=calibrate(&src->pool,p,line);
#endif
    return p;
}

static int valid(unsigned seed)
{
    Mind *m=&state.m;
#ifdef POOLED
    if (!pool_valid(&state.pool)) return 0;
#ifdef RATE
    if (!valid_ranking(&state.ranking)) return 0;
    for (unsigned i=0;i<WORLDS;i++) if (!valid_rates(&state.rates[i])) return 0;
#endif
#endif
    if (state.version!=VERSION || m->mode!=1 || !mind_valid(m,seed,WIDTH)) return 0;
    for (unsigned i=0;i<LINES;i++) if (!valid_search(state.publisher+i)) return 0;
    uint64_t lived=0;
    for (unsigned i=0;i<WORLDS;i++) {
        World *w=m->world+i;
        Local *l=state.local+i;
        if (w->rng && (!valid_search(&l->resident) || !valid_trace(&l->trace) ||
                       l->resident.phase!=w->ticks%WINDOW)) return 0;
        if (!w->rng && w->ticks) return 0;
        lived+=w->ticks;
    }
    return lived==m->lived;
}

static unsigned schedule(unsigned seed)
{
    return (seed*2654435761u+7171u)|1u;
}

static void enter(unsigned handle)
{
    Mind *m=&state.m;
    if (handle>=WORLDS) _exit(8);
#ifdef RATE
    if (!m->world[handle].rng) state.rates[handle].selected=state.ranking.selected;
#endif
    if (!m->world[handle].rng)
        start_search(&state.local[handle].resident,published(&state,LIVE),schedule(m->seed));
    if (m->current!=handle) {
        /* No half-scored candidate or book may cross a handle boundary.
           Only the incumbent programs affect decisions in the next world. */
        for (unsigned i=0;i<LINES;i++) {
            Search *s=state.publisher+i;
            Audit a=s->audit;
            start_search(s,s->parent,schedule(m->seed)^(unsigned)m->world[handle].ticks);
            s->audit=a;
        }
    }
    if (!mind_world(m,handle)) _exit(8);
}

static uint16_t predict(void)
{
    Mind *m=&state.m;
    Local *l=state.local+m->current;
    uint16_t base=mind_predict(m,&tick);
    features(&f,&l->trace,m->world+m->current,&tick,base);
    Input in={m,&tick,&f};
#ifdef POOLED
    preview(in);
#endif
    Input resident=in;
#ifdef RATE
    Frame alternate;
    Rates *bank=state.rates+m->current;
    rank_forecasts(bank,in);
    apply_rate(&alternate,&f,bank);
    resident.f=&alternate;
#endif
    proposals_mode(&l->resident,live,resident,LIVE);
    for (unsigned i=0;i<LINES;i++) proposals_mode(state.publisher+i,live+1+i,in,i);
    return live[0].q[0];
}

static unsigned observe(unsigned bit)
{
    Mind *m=&state.m;
    Local *l=state.local+m->current;
    learn(&l->resident,live,bit,LIVE);
    for (unsigned i=0;i<LINES;i++) learn(state.publisher+i,live+1+i,bit,i);
#ifdef POOLED
    credit(&state.pool,f.bucket,bit);
#endif
#ifdef RATE
    rank_observe(&state.ranking,bit);
    update_rates(state.rates+m->current,&f,bit);
#endif
    record(&l->trace,&f,bit);
    return mind_observe(m,&tick,bit);
}

/* Evaluation forks have no write path back into the publisher. All arms
   read exactly the same fresh activations and local context evidence. */
static void begin_target(const Study *src)
{
    const Mind *m=&src->m;
    if (m->lived>REPLAY_LIMIT || !replay_init(&replay,m->seed,m->lived)) _exit(10);
    memset(&test_trace,0,sizeof test_trace);
#ifdef RATE
    memset(&test_rates,0,sizeof test_rates);
    test_rates.selected=src->ranking.selected;
#endif
    Policy full=published(src,LIVE), cold=initial();
    Policy p[ARMS]={0};
    p[ALL]=full;
    p[SCRATCH]=cold;
    p[FROZEN]=published(src,FIXED);
    p[SWAP]=(Policy){full.skill,cold.rule};
    p[RESET]=(Policy){cold.skill,full.rule};
    p[UNGATED]=published(src,OPEN);
    EACH start_search(&arms[active[i]],p[active[i]],schedule(m->seed));
}

static void target_prediction(void)
{
    if (replay.seen>=REPLAY_FRESH_BITS) _exit(11);
    uint16_t q[ARMS]={0};
    replay_predict(&replay,&q[REPLAY]);
    q[CORE]=replay.fresh_q;
    const Mind *m=&replay.mind;
    features(&f,&test_trace,m->world+m->current,&replay.fresh_tick,q[CORE]);
    Input in={m,&replay.fresh_tick,&f};
#ifdef RATE
    Frame alternate;
    apply_rate(&alternate,&f,&test_rates);
#endif
    EACH {
        unsigned k=active[i];
#ifdef RATE
        in.f=modes[k]==FIXED ? &f : &alternate;
#endif
        proposals_mode(arms+k,trial+k,in,modes[k]);
        q[k]=trial[k].q[0];
    }
    SEND(q);
}

static void target_observe(unsigned bit)
{
    EACH {
        unsigned k=active[i];
        learn(arms+k,trial+k,bit,modes[k]);
    }
#ifdef RATE
    update_rates(&test_rates,&f,bit);
#endif
    record(&test_trace,&f,bit);
    replay_observe(&replay,bit);
    SEND(replay.spent);
}

int main(void)
{
    if (box_enter()) _exit(1);
    uint32_t h[4], ready[2]={0x4d494e44u,sizeof state+8};
    READ(h);
    if (h[0]!=ready[0] || h[2]!=WIDTH) _exit(3);
    if (h[3]) {
        if (h[3]!=ready[1]) _exit(4);
        uint64_t tag;
        READ(state);
        READ(tag);
        if (tag!=checksum() || !valid(h[1])) _exit(5);
    } else {
        if (!mind_init(&state.m,h[1],WIDTH)) _exit(6);
        state.version=VERSION;
        state.m.mode=1;
        for (unsigned i=0;i<LINES;i++)
            start_search(state.publisher+i,initial(),schedule(h[1]));
    }
    SEND(ready);
    int pending=0, forked=0, target=0;
    for (;;) {
        unsigned char c;
        READ(c);
        if (c=='Q') _exit(0);
        if (pending) {
            if (c!='0' && c!='1') _exit(7);
            if (target) target_observe(c-'0');
            else {
                unsigned steps=observe(c-'0');
                SEND(steps);
            }
            pending=0;
        } else if (target) {
            if (c=='P') { target_prediction(); pending=1; }
            else if (c=='E') { target=0; SEND(replay.seen); }
            else _exit(9);
        } else if (c=='W') {
            unsigned handle, cost=128u*WIDTH;
            READ(handle);
            enter(handle);
            SEND(cost);
        } else if (c=='P' && state.m.current<WORLDS) {
            uint16_t q=predict();
            SEND(q);
            pending=1;
        } else if (c=='R' && !forked) { save=state; forked=1; }
        else if (c=='E' && forked) { state=save; forked=0; }
        else if (c=='T' && !forked) { begin_target(&state); SEND(replay.budget); target=1; }
        else if (c=='S' && !forked) {
            uint64_t tag=checksum();
            SEND(state);
            SEND(tag);
        } else if (c=='A' && !forked) {
            SEND(state.m.lived);
            for (unsigned i=0;i<LINES;i++) {
                Policy p=published(&state,i);
                SEND(p);
                SEND(state.publisher[i].audit);
            }
#ifdef RATE
            SEND(state.ranking.selected);
#endif
        } else _exit(12);
    }
}
