#include "steer.h"
#include <math.h>
#include <string.h>

static float dot4(Vec a, Vec b)
{
    Vec c=a*b;
    return (c[0]+c[1])+(c[2]+c[3]);
}

static float clamp(float x, float lo, float hi)
{
    return x<lo ? lo : (x>hi ? hi : x);
}

/* Six context maps, independent of the seed, source and future length.
   Keys use only the past 64 bits and local position. */
static unsigned key(const World *w, unsigned k)
{
    if (k<2) return w->history & (k ? 255u : 15u);
    unsigned stride=8u<<(k-2);
    unsigned lag=(w->history>>(stride-1))&1u;
    return 4u*(w->ticks%stride)+2u*lag+(w->history&1u);
}

int valid_trace(const Trace *h)
{
    for (unsigned k=0;k<MAPS;k++) {
        if (!(fabsf(h->trust[k])<=8.f)) return 0;
        for (unsigned a=0;a<256;a++) {
            const Cell *c=&h->map[k][a];
            unsigned n=c->count[0]+c->count[1];
            if (n>8192 || n<c->count[0] || c->ones>n) return 0;
            for (unsigned i=0;i<4;i++)
                if (!(fabsf(c->mean[0][i])<=4.01f && fabsf(c->mean[1][i])<=4.01f))
                    return 0;
        }
    }
    return 1;
}

void features(Frame *f, const Trace *h, const World *w, const Tick *t, uint16_t q)
{
    memset(f,0,sizeof *f);
    f->base=q;
    for (unsigned j=0;j<WIDTH;j++) f->hidden+=t->resident[j].voice*(1.f/WIDTH);
    for (unsigned k=0;k<MAPS;k++) {
        const Cell *c=&h->map[k][f->addr[k]=key(w,k)];
        unsigned n=c->count[0]+c->count[1];
        float p=f->local[k]=(c->ones+.5f)/(n+1.f);
#ifdef RATE
        f->distance[k]=1;
#endif
        if (n<2) continue;
        /* Abstain far from the anchor. A contrast needs evidence for BOTH
           outcomes. The local bit estimate can act without a contrast. */
        unsigned win=c->count[1], fail=c->count[0];
        Vec anchor=((float)win*c->mean[1]+(float)fail*c->mean[0])*(1.f/n);
        Vec distance=f->hidden-anchor;
        float d=dot4(distance,distance);
        if (d>9.f) continue;
        float support=n/(n+4.f);
        float overlap=(win/(win+2.f))*(fail/(fail+2.f));
#ifdef RATE
        f->support[k]=support;
        f->distance[k]=1.f+.25f*d;
#endif
        f->weight[k]=support*expf(h->trust[k])/(1.f+.25f*d);
        f->delta[k]=(c->mean[1]-c->mean[0])*overlap;
        /* Inverse of the core's bounded readout, with finite evidence. */
        float z=2*p-1;
        f->shift[k]=clamp(z/(1.f-fabsf(z)),-10,10);
    }
#ifdef POOLED
    bucketize(f);
#endif
}

#ifdef POOLED
void bucketize(Frame *f)
{
    float sum=0, support=0, forecast=0;
    for (unsigned k=0;k<MAPS;k++) {
        forecast+=f->weight[k]*f->shift[k];
        sum+=f->weight[k];
        if (f->weight[k]>support) support=f->weight[k];
    }
    f->bucket=((forecast>=0)==(f->base>=32768)) + 2*(fabsf(forecast)>=sum) + 4*(support>=3);
}
#endif

void record(Trace *h, const Frame *f, unsigned bit)
{
    unsigned ok=(f->base>=32768)==bit;
    float core=f->base/65536.f;
    for (unsigned k=0;k<MAPS;k++) {
        Cell *c=&h->map[k][f->addr[k]];
        float p=f->local[k];
        float advantage=logf(bit ? p/core : (1.f-p)/(1.f-core));
        h->trust[k]=clamp(.985f*h->trust[k]+advantage,-8,8);
        if (c->count[0]+c->count[1]>=8192) {
            c->count[0]/=2;
            c->count[1]/=2;
            c->ones/=2;
            if (c->ones>c->count[0]+c->count[1]) --c->ones;
        }
        c->ones+=bit;
        c->mean[ok]+=(f->hidden-c->mean[ok])*(1.f/++c->count[ok]);
    }
}

/* Feed transient voices through the actual resident decoders and hiring
   weights. Neither the native learner nor its pending tick is writable. */
uint16_t steer(Input in, const Skill *p)
{
    const Frame *f=in.f;
#ifdef POOLED
    Skill action={{8,8,8,8,8,8,p->w[f->bucket],8}};
    p=&action;
#endif
    const World *w=&in.m->world[in.m->current];
    Vec contrast={0};
    float sum=0, signal=0;
    for (unsigned k=0;k<MAPS;k++) {
        float a=p->w[k]*f->weight[k];
        sum+=a;
        signal+=a*f->shift[k];
        contrast+=a*f->delta[k];
    }
    if (sum==0 || p->w[6]==0) return f->base;
    float mix=(p->w[6]/15.f)*(sum/(sum+8.f));
    contrast*=p->w[7]/(8.f*sum);
    float vote=0, total=0;
    for (unsigned j=0;j<WIDTH;j++) {
        const Neuron *n=&w->neuron[j];
        Vec a=in.t->resident[j].voice, dec=n->pair[n->active].decoder;
        float correction=(signal/sum-dot4(a,dec))/(.125f+dot4(dec,dec));
        Vec step=mix*(correction*dec+contrast);
        float norm=dot4(step,step);
        if (norm>16) step*=4.f/sqrtf(norm);
        Vec voice=a+step;
        for (unsigned i=0;i<4;i++) voice[i]=clamp(voice[i],-4,4);
        float x=dot4(voice,dec);
        vote+=n->hire*(.5f+.5f*x/(1+fabsf(x)));
        total+=n->hire;
    }
    return (uint16_t)clamp(vote/total*65536.f+.5f,1,65535);
}
