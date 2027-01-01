#include "generate.h"
#include <math.h>
#include <string.h>

void sample_moment(Moments *m,unsigned bit,float prediction)
{
    if (m->count++>=LAGS) {
        double y=bit, e=y-prediction;
        m->y[0]+=y;
        m->y[1]+=e;
        m->yy[0]+=y*y;
        m->yy[1]+=e*e;
        for (unsigned j=0;j<LAGS;++j) {
            double x=(m->history>>j)&1u;
            m->x[j]+=x;
            m->xy[0][j]+=x*y;
            m->xy[1][j]+=x*e;
        }
    }
    m->history=(m->history<<1)|bit;
}

void estimate(const Moments *m,Code out[2])
{
    memset(out,0,sizeof(Code)*2);
    if (m->count<=LAGS) return;
    double n=m->count-LAGS;
    for (unsigned k=0;k<2;++k) {
        double peak=0, scores[LAGS];
        for (unsigned j=0;j<LAGS;++j) {
            double x=m->x[j],y=m->y[k];
            double den=x*(n-x)*(n*m->yy[k]-y*y);
            double cov=n*m->xy[k][j]-x*y;
            scores[j]=den>0 ? cov*cov/den : 0;
            if (scores[j]>peak) peak=scores[j];
        }
        if (peak>0)
            for (unsigned j=0;j<LAGS;++j) out[k].v[j]=scores[j]/peak;
    }
}

void publish(Library *lib,unsigned slot,const Code codes[2])
{
    lib->last=codes[0];
    unsigned visits=++lib->visits[slot];
    for (unsigned k=0;k<2;++k)
        for (unsigned j=0;j<LAGS;++j) {
            float *x=&lib->mean[slot][k].v[j];
            *x+=(codes[k].v[j]-*x)/visits;
        }
    /* A single world's repeated visits cannot create cross-world support. */
    for (unsigned j=0;j<LAGS;++j) {
        double pairs=0, raw=0, residual=0;
        unsigned n=0;
        for (unsigned w=0;w<WORLDS;++w) {
            double x=lib->mean[w][0].v[j];
            pairs+=raw*x;
            raw+=x;
            residual+=lib->mean[w][1].v[j];
            n+=(lib->visits[w]!=0);
        }
        lib->policy[POOL].v[j]=raw/n;
        lib->policy[AGREE].v[j]=n<2 ? 0.f : sqrt(2*pairs/(n*(n-1)));
        lib->policy[RESIDUAL].v[j]=residual/n;
    }
}

static unsigned draw(unsigned *p)
{
    unsigned x=*p;
    x^=x<<13;
    x^=x>>17;
    x^=x<<5;
    return *p=x;
}

/* Unordered address dimensions are sampled without replacement. */
static unsigned tap(Generator *s,const Code *code,uint64_t used)
{
    double cdf[LAGS],total=0;
    for (unsigned i=0;i<LAGS;++i) {
        double v=code->v[i];
        total+=((used>>i)&1u) ? 0. : .002+v*v;
        cdf[i]=total;
    }
    double r=(draw(&s->rng)+.5)*0x1p-32*total;
    unsigned k=0;
    while (k+1<LAGS && r>=cdf[k]) ++k;
    return k+1;
}

void synthesize(Generator *s,const Library *lib,unsigned seed,unsigned arm,Mind *m)
{
    memset(s,0,sizeof *s);
    s->arm=arm;
    s->rng=(seed*2654435761u+0x682f12u)|1u;
    unsigned perm=s->rng^0x74564100u;
    Code shuffled=lib->policy[POOL];
    for (unsigned k=LAGS-1;k>0;--k) {
        unsigned j=draw(&perm)%(k+1);
        float tmp=shuffled.v[j];
        shuffled.v[j]=shuffled.v[k];
        shuffled.v[k]=tmp;
    }
    if (arm<=RESIDUAL_FIXED) s->prior=lib->policy[arm%3];
    if (arm==RECENT) s->prior=lib->last;
    if (arm==SHUFFLE) s->prior=shuffled;
    if (arm!=JOINT) m->publications+=!m->publications;
    for (unsigned i=0;i<WIDTH;++i) {
        uint8_t taps[8]={0};
        uint64_t used=0;
        for (unsigned j=0;j<i;++j) {
            volatile unsigned choice=tap(s,&s->prior,used);
            taps[j]=choice;
            used|=UINT64_C(1)<<(choice-1);
        }
        if (arm!=JOINT) memcpy(m->archive[i],taps,8);
    }
}

void rewrite(Generator *s,const Code codes[2],World *world)
{
    int fixed=(s->arm>=POOL_FIXED && s->arm<=RESIDUAL_FIXED) || s->arm==UNIFORM;
    Code mixed;
    ++s->blocks;
    for (unsigned j=0;j<LAGS;++j) {
        float *x=&s->local.v[j];
        *x+=(codes[s->arm==RESIDUAL || s->arm==RESIDUAL_FIXED].v[j]-*x)/s->blocks;
        float prior=s->prior.v[j];
        float local=s->arm==PRIVATE ? *x : .5f*(prior+*x);
        mixed.v[j]=fixed ? prior : local;
    }
    for (unsigned i=1;i<WIDTH;++i) {
        Neuron *n=&world->neuron[i];
        Learner *resident=&n->pair[n->active];
        Learner *trial=&n->pair[1-n->active];
        unsigned pos=draw(&s->rng)%i;
        uint64_t used=0;
        for (unsigned j=0;j<7;++j) {
            unsigned t=resident->program.tap[j];
            if (t) used|=UINT64_C(1)<<(t-1);
        }
        volatile unsigned next=tap(s,&mixed,used);
        Learner shadow;
        if (s->arm==JOINT) trial=&shadow;
        /* The first incumbent can be an ordinary birth challenger, so
           canonicalize gaps and repeated taps before making a new trial. */
        *trial=*resident;
        memset(trial->memory,0,sizeof trial->memory);
        trial->error=0.f;
        uint8_t *taps=trial->program.tap;
        uint64_t seen=0;
        for (unsigned j=0;j<7;++j) {
            unsigned old=taps[j];
            if (j>=i) taps[j]=0;
            else if (j==pos) taps[j]=next;
            else if (!old || ((seen>>(old-1))&1u)) {
                unsigned k=0;
                while (((used|seen)>>k)&1u || k+1==next) ++k;
                taps[j]=k+1;
            }
            if (taps[j]) seen|=UINT64_C(1)<<(taps[j]-1);
        }
        if (s->arm==JOINT) {
            /* Retain the candidate construction and clearing costs. */
            __asm__ volatile("" : : "m"(shadow) : "memory");
            continue;
        }
        ++s->proposals;
        s->changes+=memcmp(resident->program.tap,taps,7)!=0;
    }
}
