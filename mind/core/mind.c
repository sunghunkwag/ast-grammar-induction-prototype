#include "mind.h"
#include <string.h>

#define SIGNATURE 0x4d494e44u
#define VERSION 1u

static inline uint32_t draw(uint32_t *s)
{
    uint32_t x=*s;
    x^=x<<13; x^=x>>17; x^=x<<5;
    return *s=x;
}
static inline float dot(Vec a, Vec b)
{
    Vec c=a*b;
    return (c[0]+c[1])+(c[2]+c[3]);
}
static inline Vec bounded(Vec x)
{
    const Vec hi={4,4,4,4}, lo={-4,-4,-4,-4};
    Vec y=__builtin_ia32_minps(x,hi);
    return __builtin_ia32_maxps(y,lo);
}
static inline float clip(float x, float lo, float hi)
{
    return x<lo ? lo : (x>hi ? hi : x);
}

int mind_init(Mind *m, uint32_t seed, uint32_t width)
{
    if (!width || width>MAX_WIDTH) return 0;
    memset(m,0,sizeof *m);
    m->magic=SIGNATURE; m->version=VERSION;
    m->width=width; m->seed=seed; m->current=WORLDS;
    return 1;
}
int mind_valid(const Mind *m, uint32_t seed, uint32_t width)
{
    if (m->magic!=SIGNATURE || m->version!=VERSION || m->seed!=seed ||
        !width || width>MAX_WIDTH || width!=m->width || m->mode>2 ||
        m->current>WORLDS) return 0;
    if (m->current<WORLDS && !m->world[m->current].rng) return 0;
    for (unsigned i=0;i<width;i++) {
        if (m->archive[i][7]>7) return 0;
        for (unsigned k=0;k<7;k++) if (m->archive[i][k]>64) return 0;
    }
    for (unsigned w=0;w<WORLDS;w++) {
        const World *a=&m->world[w];
        for (unsigned i=0;i<width;i++) {
            const Neuron *n=&a->neuron[i];
            if (n->active>1 || (a->rng && !(n->hire>=0.001f && n->hire<=64.f))) return 0;
            for (int b=0;b<2;b++) {
                const Program *p=&n->pair[b].program;
                if (p->ear>i || p->gate>7) return 0;
                for (int t=0;t<7;t++) if (p->tap[t]>64) return 0;
            }
        }
    }
    return 1;
}

/* An unelected candidate gets a bounded data-only rewrite. A new address map
   has its own empty memory. A rule-only trial keeps its parent's observations. */
static void propose(World *w, unsigned i)
{
    Neuron *n=&w->neuron[i];
    Learner *parent=&n->pair[n->active], *trial=&n->pair[1-n->active];
    *trial=*parent;
    parent->error=trial->error=0;
    Program *p=&trial->program;
    unsigned op=draw(&w->rng)%16;
    uint32_t v=draw(&w->rng);
    if (op<7) {
        p->tap[op]=(v&3)==0 ? 0 : 1+(v>>2)%((v&4)?64:12);
    } else if (op==7) p->gate=v%8;
    else if (op==8) p->ear=v%(i+1);
    else {
        int8_t *coef=op<12 ? &p->rate[op-9] :
                     op<14 ? &p->readout[op-12] : &p->hearing[op-14];
        *coef=(int8_t)clip((float)*coef+(int)(v%65)-32,-120,120);
    }
    if (memcmp(&parent->program,p,8)!=0)
        memset(trial->memory,0,sizeof trial->memory);
}

int mind_world(Mind *m, uint32_t handle)
{
    if (handle>=WORLDS) return 0;
    m->current=handle;
    World *w=&m->world[handle];
    if (w->rng) return 1;
    /* Identity is a storage key only. Identical births have identical RNGs. */
    w->rng=(m->seed*2654435761u+17u)|1u;
    uint32_t lottery=w->rng^0xa71e57u;
    for (unsigned i=0;i<m->width;i++) {
        Neuron *n=&w->neuron[i];
        n->hire=1;
        Learner *l=&n->pair[0];
        Program *p=&l->program;
        for (unsigned k=0;k<i%8;k++) p->tap[k]=k+1;
        p->ear=i ? 1+draw(&w->rng)%i : 0;
        p->rate[0]=48; p->rate[1]=6; p->rate[2]=2;
        p->readout[0]=8; p->hearing[0]=12;
        l->decoder=(Vec){.5f,.5f,.5f,.5f};
        for (unsigned j=0;j<4;j++) {
            l->decoder[j]+=((int)(draw(&w->rng)%33)-16)*(1.f/128);
            l->ear[j]=((int)(draw(&w->rng)%33)-16)*(1.f/128);
        }
        if (m->publications && m->mode==0) memcpy(p,m->archive[i],8);
        if (m->publications && m->mode==2) {
            for (unsigned k=0;k<i%8;k++) p->tap[k]=1+draw(&lottery)%64;
            p->gate=draw(&lottery)%8;
        }
        propose(w,i);
    }
    return 1;
}

static inline unsigned gather(uint64_t history, uint8_t tap)
{
    return (unsigned)((history>>((tap-1u)&63)) & (tap!=0));
}
static inline void emit(const Learner *l, uint64_t history, const Signal *live, Signal *out)
{
    const Program *p=&l->program;
    Vec heard=p->ear ? live[p->ear-1].voice : (Vec){0,0,0,0};
    out->heard=heard;
    out->reply=(Vec){0,0,0,0};
    unsigned a=0;
    for (unsigned k=0;k<7;k++) a|=gather(history,p->tap[k])<<k;
    if (p->gate && dot(heard,l->ear)>0) a^=1u<<(p->gate-1);
    out->address=a;
    out->voice=bounded(l->memory[a]+l->ear*heard);
    float x=dot(l->decoder,out->voice);
    out->p=.5f+.5f*x/(1.f+__builtin_fabsf(x));
}

uint16_t mind_predict(const Mind *m, Tick *t)
{
    const World *w=&m->world[m->current];
    float vote=0, total=0;
    for (unsigned i=0;i<m->width;i++) {
        const Neuron *n=&w->neuron[i];
        emit(&n->pair[n->active],w->history,t->resident,&t->resident[i]);
        emit(&n->pair[1-n->active],w->history,t->resident,&t->trial[i]);
        vote+=n->hire*t->resident[i].p;
        total+=n->hire;
    }
    t->p=vote/total;
    return (uint16_t)clip(t->p*65536.f+.5f,1,65535);
}

static inline void learn(Learner *l, Signal *s, Signal *speakers, float e, int elected)
{
    Program *p=&l->program;
    float e2=e*e;
    l->error+=e2;
    Vec own=l->decoder*e;
    /* The reply is computed solely from this learner's local error. It never
       includes received replies. Speculative listeners may not change speakers. */
    if (elected && p->ear) speakers[p->ear-1].reply+=own*l->ear;
    float rate=clip((p->rate[0]+e*(p->rate[1]+e*p->rate[2]))*(1.f/128),.01f,.98f);
    float read=(p->readout[0]+e*p->readout[1])*(1.f/512);
    float hear=(p->hearing[0]+e*p->hearing[1])*(1.f/256);
    l->memory[s->address]=bounded(l->memory[s->address]+rate*(own+.25f*s->reply));
    l->ear=bounded(l->ear+hear*own*s->heard);
    l->decoder=bounded(l->decoder+(read*e)*s->voice);
}

uint32_t mind_observe(Mind *m, Tick *t, unsigned bit)
{
    World *w=&m->world[m->current];
    float y=(float)bit, baseline=(y-t->p)*(y-t->p);
    /* Reverse topological order delivers all direct messages once. */
    for (unsigned i=m->width;i--;) {
        Neuron *n=&w->neuron[i];
        float e=y-t->resident[i].p;
        learn(&n->pair[n->active],&t->resident[i],t->resident,e,1);
        learn(&n->pair[1-n->active],&t->trial[i],t->resident,y-t->trial[i].p,0);
        n->hire=clip(n->hire*(1.f+.25f*(baseline-e*e)),.01f,32.f);
    }
    w->history=(w->history<<1)|bit;
    ++m->lived;
    if (++w->ticks%PERIOD==0) {
        ++m->publications;
        for (unsigned i=0;i<m->width;i++) {
            Neuron *n=&w->neuron[i];
            if (n->pair[1-n->active].error+.125f<n->pair[n->active].error) {
                n->active=1-n->active;
                ++w->changes;
            }
            /* Only the address program travels. No prediction, activation,
               memory cell, reward, history or readout crosses worlds. */
            memcpy(m->archive[i],&n->pair[n->active].program,8);
            propose(w,i);
        }
    }
    return 2*m->width;
}
