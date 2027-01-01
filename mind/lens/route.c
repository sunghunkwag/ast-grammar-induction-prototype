#include "route.h"
#include <math.h>
#include <string.h>

static inline float dot4(Vec a,Vec b)
{
    Vec c=a*b;
    return (c[0]+c[1])+(c[2]+c[3]);
}

static inline float decode(float z)
{
    return .5f+.5f*z/(1.f+fabsf(z));
}

static inline void put(float x[12], Vec a, Vec b, Vec c)
{
    memcpy(x,&a,sizeof a);
    memcpy(x+4,&b,sizeof b);
    memcpy(x+8,&c,sizeof c);
}

static inline float inner(const float *x,const float *w)
{
    float z=0;
    for (unsigned k=0;k<12;++k) z+=x[k]*w[k];
    return z;
}

/* Only private voices, their addresses and *previous* evidence enter this
   computation. In particular no base probabilities or control decisions. */
static void select_voices(const Output *o, const Evidence *h,
                          const Policy policy[SELECTORS], Routing *r)
{
    for (unsigned i=0;i<WIDTH;++i) {
        Vec a=o->a.x[i],b=o->b.x[i];
        Vec u={1.f,dot4(a,a),dot4(b,b),dot4(a,b)};
        unsigned ka=o->a.original.resident[i].address;
        unsigned kb=o->b.original.resident[i].address;
        put(r->x[i][0],u,a*a-b*b,a-b);
        put(r->x[i][1],u,u*h->fast[i],u*h->slow[i]);
        put(r->x[i][2],u,u*h->a[i][ka],u*h->b[i][kb]);
        for (unsigned j=0;j<SELECTORS;++j) {
            float l=inner(r->x[i][j%METHODS],policy[j].w);
            float v=l < -12.f ? -12.f : l > 12.f ? 12.f : l;
            r->t[j][i]=1.f/(1.f+expf(-v));
            r->slope[j][i]=fabsf(l)<12.f ? 1.f : 0.f;
        }
    }
}

void route(const Twin *m,const Output *o,const Evidence *h,
           const Policy policy[SELECTORS],Routing *r)
{
    select_voices(o,h,policy,r);
    const World *w=&m->a.base.world[m->a.base.current];
    float vote[OUTPUTS]={0};
    for (unsigned i=0;i<WIDTH;++i) {
        const Neuron *n=&w->neuron[i];
        Vec d=n->pair[n->active].decoder;
        Vec b=o->b.original.resident[i].voice;
        Vec delta=o->a.original.resident[i].voice-b;
        r->weight[i]=o->a.weight[i];
        r->z[i]=dot4(d,b);
        r->gap[i]=dot4(d,delta);
        for (unsigned j=0;j<OUTPUTS;++j) {
            float t=j<SELECTORS ? r->t[j][i] : .5f;
            Vec voice=b+t*delta;
            float z=dot4(d,voice);
            vote[j]+=r->weight[i]*decode(z);
            if (j<SELECTORS) {
                float divisor=1.f+fabsf(z);
                r->slope[j][i]*=.5f*r->weight[i]*r->gap[i]*t*(1.f-t)/(divisor*divisor);
            }
        }
    }
    memcpy(r->p,vote,sizeof r->p);
    for (unsigned j=0;j<OUTPUTS;++j) r->q[j]=quantize(vote[j]);
}

static inline void trace(float *x,float value,float rate,int replay)
{
    volatile float next=*x+rate*(value-*x);
    if (!replay) *x=next;
}

void reward(const Output *o,Evidence *h,Policy policy[SELECTORS],
            const Routing *r,unsigned bit,int branch,int replay)
{
    float y=(float)bit;
    for (unsigned j=0;j<SELECTORS;++j) {
        float grad[12]={0};
        float p=r->p[j], factor=(y-p)/(p*(1.f-p));
        for (unsigned i=0;i<WIDTH;++i) {
            float scale=r->slope[j][i]*factor;
            const float *x=r->x[i][j%METHODS];
            for (unsigned k=0;k<12;++k) grad[k]+=scale*x[k];
        }
        for (unsigned k=0;k<12;++k) {
            float g=grad[k], total=policy[j].g2[k]+g*g;
            float step=policy[j].w[k]+.25f*g/sqrtf(1.f+total);
            volatile float next=step < -4.f ? -4.f : step > 4.f ? 4.f : step;
            if (!replay && !(branch && j>=2*METHODS)) {
                policy[j].w[k]=next;
                policy[j].g2[k]=total;
            }
        }
    }
    for (unsigned i=0;i<WIDTH;++i) {
        unsigned ka=o->a.original.resident[i].address;
        unsigned kb=o->b.original.resident[i].address;
        float eb=y-decode(r->z[i]), ea=y-decode(r->z[i]+r->gap[i]);
        float credit=eb*eb-ea*ea;
        trace(&h->fast[i],credit,1.f/8,replay);
        trace(&h->slow[i],credit,1.f/128,replay);
        trace(&h->a[i][ka],credit,.25f,replay);
        trace(&h->b[i][kb],credit,.25f,replay);
    }
}
