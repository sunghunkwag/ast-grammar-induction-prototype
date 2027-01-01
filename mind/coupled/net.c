#include "net.h"
#include <math.h>
#include <string.h>
#define PAIR_VERSION 0x434e4401u
_Static_assert(RES==16 && DIM==289 && OWN==49 && COST==14752,"changed representation");
typedef unsigned Mask __attribute__((vector_size(16)));

void layer_init(Layer *m)
{
    memset(m,0,sizeof *m);
    m->magic=PAIR_VERSION;
}

void layer_fork(Layer *m)
{
    memset(m->private,0,sizeof m->private);
    for (unsigned j=0;j<COUNT;++j) {
        memset(&m->head[j].sum,0,sizeof(Coeff));
        if (j%GROUP==3) memset(&m->head[j].w,0,sizeof(Coeff));
        if (j%GROUP==4) m->head[j].w=m->head[j-4].w;
    }
}

int layer_valid(const Layer *m)
{
    if (m->magic!=PAIR_VERSION) return 0;
    for (unsigned j=0;j<COUNT;++j)
        for (unsigned k=0;k<4*BLOCKS;++k) {
            float w=m->head[j].w.scalar[k], g=m->head[j].sum.scalar[k];
            if (!(fabsf(w)<=4.f && g>=0.f && isfinite(g))) return 0;
            if ((k>=DIM || (j%GROUP==1 && k>=OWN)) && (w!=0.f || g!=0.f)) return 0;
        }
    for (unsigned w=0;w<WORLDS;++w) {
        if (m->private[w].pos>=HISTORY) return 0;
        for (unsigned t=0;t<HISTORY;++t)
            for (unsigned i=0;i<RES;++i)
                if (!(m->private[w].h[t][i]>=0.f && m->private[w].h[t][i]<=1.000001f)) return 0;
    }
    return 1;
}

static inline float total(Vec v)
{
    return (v[0]+v[1])+(v[2]+v[3]);
}

static inline float product(const Coeff *a, const Coeff *b)
{
    Vec r={0};
    for (unsigned k=0;k<BLOCKS;++k) r+=a->v[k]*b->v[k];
    return total(r);
}

static inline unsigned design(unsigned j)
{
    return j%GROUP<3 ? j%GROUP : 0;
}

void listen(const Layer *m, unsigned world, const Output *o, Pass *p)
{
    const Delay *ring=&m->private[world];
    float *f=p->f[0].scalar, *e=f+1, *h=e+RES;
    f[0]=1.f;
    for (unsigned i=0;i<RES;++i) {
        const HiredTick *bank=i<WIDTH ? &o->a : &o->b;
        Vec x=bank->x[i%WIDTH];
        e[i]=2.f*bank->original.resident[i%WIDTH].p-1.f;
        h[i]=total(x*x);
        h[RES+i]=e[i]*h[i];
    }
    /* The three zero padding lanes permit identical SIMD passes for all heads. */
    memset(f+OWN,0,(4*BLOCKS-OWN)*sizeof(float));
    p->f[1]=p->f[2]=p->f[0];
    unsigned k=OWN;
    for (unsigned i=0;i<RES;++i)
        for (unsigned j=0;j<RES;++j) if (i!=j) {
            f[k]=e[i]*h[j];
            p->f[2].scalar[k++]=e[i]*ring->h[ring->pos][j];
        }
    for (unsigned i=0;i<3;++i) p->inv[i]=1.f/(1.f+product(&p->f[i],&p->f[i]));
    float base=logf((float)o->q[0]/(65536.f-o->q[0]));
    for (unsigned j=0;j<COUNT;++j) {
        float z=base+product(&m->head[j].w,&p->f[design(j)]);
        float u=expf(-fabsf(z));
        p->prob[j]=(z<0.f ? u : 1.f)/(1.f+u);
        p->q[j]=quantize(p->prob[j]);
    }
}

static inline Vec keep(Vec old, Vec next, Mask mask)
{
    /* Even a discarded update must be computed. */
    volatile Vec candidate=next;
    return (Vec)(((Mask)candidate & mask) | ((Mask)old & ~mask));
}

void update_layer(Layer *m, unsigned world, const Pass *p, unsigned bit, int target, int replay)
{
    for (unsigned j=0;j<COUNT;++j) {
        Readout *a=&m->head[j];
        unsigned kind=design(j);
        const Coeff *f=&p->f[kind];
        float r=(float)bit-p->prob[j], rate=r*p->inv[kind];
        unsigned active=0u-(unsigned)(!replay && !(target && j%GROUP==4));
        Mask mask={active,active,active,active};
        const Vec hi={4,4,4,4}, lo={-4,-4,-4,-4};
        for (unsigned k=0;k<BLOCKS;++k) {
            Vec old=a->w.v[k], v=f->v[k], next;
            if (j<GROUP) {
                Vec g=r*v;
                Vec accum=a->sum.v[k]+g*g;
                a->sum.v[k]=keep(a->sum.v[k],accum,mask);
                next=old+.02f*g/__builtin_ia32_sqrtps(1.f+accum);
            } else if (j<2*GROUP) {
                next=old+(.5f*rate)*v;
            } else {
                const Vec edge={.999f,.99f,.99f,.99f};
                Vec damped=4*k<OWN-1 ? .999f*old : (4*k==OWN-1 ? edge*old : .99f*old);
                next=damped+rate*v;
            }
            next=__builtin_ia32_maxps(lo,__builtin_ia32_minps(hi,next));
            a->w.v[k]=keep(old,next,mask);
        }
    }
    if (!replay) {
        Delay *ring=&m->private[world];
        memcpy(ring->h[ring->pos],p->f[0].scalar+1+RES,RES*sizeof(float));
        ring->pos=(ring->pos+1)%HISTORY;
    }
}
