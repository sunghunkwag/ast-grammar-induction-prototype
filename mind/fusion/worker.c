#include "generate.h"
#include "box.h"
#include <errno.h>
#include <unistd.h>

/* Share the exact private update and replay-label handling with the prior study. */
#include "../trust/twin.c"

typedef struct {
    Twin twin;
    Library lib;
    Generator gen;
    Moments visit[WORLDS], block[WORLDS];
    unsigned version, arm, visits, blocks, sampled;
    uint8_t address[WIDTH][8];
} State;
static State s;
static Output o;
enum { VERSION_CODE=0x46555301u };
_Static_assert(sizeof(State)<16*1024*1024,"snapshot bound");
_Static_assert(sizeof(Code)==256,"selector tariff");

static int code_ok(const Code *x)
{
    for (unsigned j=0;j<LAGS;++j)
        if (!(x->v[j]>=0.f && x->v[j]<=1.f)) return 0;
    return 1;
}

static int valid(unsigned seed)
{
    if (s.version!=VERSION_CODE || !twin_valid(&s.twin,seed) ||
        s.arm>JOINT || s.gen.arm>JOINT || !code_ok(&s.gen.prior) || !code_ok(&s.gen.local) ||
        !code_ok(&s.lib.last) || (s.twin.branch==2 && s.gen.arm!=s.arm)) return 0;
    for (unsigned i=0;i<3;++i)
        if (!code_ok(&s.lib.policy[i])) return 0;
    for (unsigned w=0;w<WORLDS;++w) {
        if (s.visit[w].count>=VISIT || s.block[w].count>=BLOCK ||
            !code_ok(&s.lib.mean[w][0]) || !code_ok(&s.lib.mean[w][1])) return 0;
    }
    return 1;
}

static void start(unsigned w)
{
    Twin *m=&s.twin;
    if (w>=WORLDS) _exit(10);
    int birth=m->branch==1;
    if (birth || (!m->branch && !s.visit[w].count)) {
        synthesize(&s.gen,&s.lib,m->a.base.seed,s.arm,&m->a.base);
        ++s.sampled;
    }
    if (!twin_world(m,w)) _exit(10);
    if (birth || !m->branch) {
        const World *world=&m->a.base.world[w];
        for (unsigned i=0;i<WIDTH;++i) {
            const Neuron *n=&world->neuron[i];
            memcpy(s.address[i],&n->pair[n->active].program,8);
        }
    }
}

static unsigned advance_tick(unsigned a,unsigned b,int replay)
{
    Twin *m=&s.twin;
    unsigned w=m->a.base.current;
    float predicted=o.q[0]/65536.f;
    unsigned steps=learn(m,&o,a,b,replay);
    Moments *v=&s.visit[w], *block=&s.block[w];
    sample_moment(v,a,predicted);
    sample_moment(block,a,predicted);
    if (block->count==BLOCK) {
        Code codes[2];
        estimate(block,codes);
        rewrite(&s.gen,codes,&m->a.base.world[w]);
        memset(block,0,sizeof *block);
        ++s.blocks;
    }
    if (v->count==VISIT) {
        Code codes[2];
        estimate(v,codes);
        publish(&s.lib,w,codes);
        memset(v,0,sizeof *v);
        ++s.visits;
        if (m->replay) {
            /* Spend the same synthesis calls on private history. The
               sampler cannot replace a solo learner's birth or its priors. */
            Generator shadow;
            synthesize(&shadow,&s.lib,m->a.base.seed,JOINT,&m->a.base);
            ++s.sampled;
        }
    }
    return steps;
}

static unsigned observe(unsigned bit)
{
    Twin *m=&s.twin;
    if (m->replay && m->fresh>=1600) _exit(8);
    unsigned steps=advance_tick(bit,bit,0);
    if (!m->replay) return steps;
    unsigned k=m->fresh++;
    m->past[k/8]|=bit<<(7-k%8);
    unsigned n=m->fresh;
    if (n%64==0 && n<1600) {
        unsigned count=768*m->replay;
        for (unsigned i=0;i<count;++i) {
            unsigned j=(i+n-count%n)%n, l=n-64+i%64;
            forecast(m,&o);
            steps+=advance_tick((m->past[j/8]>>(7-j%8))&1u,
                                (m->past[l/8]>>(7-l%8))&1u,1);
        }
    }
    return steps;
}

static void io(void *p,size_t n,int send)
{
    unsigned char *data=p;
    while (n) {
        ssize_t k=send ? write(1,data,n) : read(0,data,n);
        if (k<0 && errno==EINTR) continue;
        if (k<=0) _exit(2);
        data+=k;
        n-=k;
    }
}
#define READ(x) io(&(x),sizeof(x),0)
#define SEND(x) io(&(x),sizeof(x),1)

int main(void)
{
    if (box_enter()) _exit(1);
    Twin *m=&s.twin;
    uint32_t h[4],ack[2]={0x4d494e44u,sizeof s};
    READ(h);
    if (h[0]!=ack[0] || h[2]!=WIDTH) _exit(3);
    if (h[3]) {
        if (h[3]!=sizeof s) _exit(4);
        READ(s);
        if (!valid(h[1])) _exit(5);
    } else {
        s.arm=JOINT;
        s.version=VERSION_CODE;
        if (!twin_init(m,h[1])) _exit(6);
    }
    SEND(ack);
    int started=0;
    for (;;) {
        unsigned char cmd;
        READ(cmd);
        if (cmd=='Q') _exit(0);
        if (cmd=='F' && !started) {
            uint32_t params[2];
            READ(params);
            s.arm=params[0];
            if (s.arm>JOINT || (params[1] && s.arm!=JOINT && s.arm!=PRIVATE)
                || !twin_fork(m,params[1])) _exit(9);
        } else if (cmd=='J') {
            uint32_t counters[2]={m->replay,m->fresh};
            SEND(counters);
        } else if (cmd=='W') {
            unsigned w;
            READ(w);
            start(w);
            started=1;
            uint32_t price=8*(2*(WIDTH*sizeof(Program)+sizeof(Rule))+sizeof m->policy[0].w+sizeof(Code));
            SEND(price);
            SEND(s.address);
            SEND(s.gen.prior);
        } else if (cmd=='P' && started) {
            forecast(m,&o);
            SEND(o.q);
            READ(cmd);
            if (cmd!='0' && cmd!='1') _exit(7);
            unsigned steps=observe(cmd-'0');
            SEND(steps);
        } else if (cmd=='S') {
            SEND(s);
        } else if (cmd=='K') {
            SEND(s.lib.policy);
        } else if (cmd=='G') {
            SEND(m->policy);
        } else if (cmd=='L') {
            unsigned ledger[]={s.visits,s.blocks,s.sampled,s.gen.proposals,s.gen.changes};
            SEND(ledger);
        } else _exit(11);
    }
}
