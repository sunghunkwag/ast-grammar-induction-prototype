#include "gate.h"
#include <math.h>
#include <string.h>

_Static_assert(sizeof(float)==sizeof(uint32_t), "32-bit gate coefficients");

static inline float clip(float x, float lo, float hi)
{
    return x<lo ? lo : (x>hi ? hi : x);
}

uint16_t quantize(float p)
{
    return (uint16_t)clip(p*65536.f+.5f, 1.f, 65535.f);
}

static float variance(const HiredTick *t)
{
    /* Raw resident probabilities, before the mixture is quantized. */
    double mean=0, sum=0;
    for (unsigned i=0; i<8; ++i) mean+=t->original.resident[i].p;
    mean/=8;
    for (unsigned i=0; i<8; ++i) {
        double d=t->original.resident[i].p-mean;
        sum+=d*d;
    }
    return (float)(sum/8);
}

void features(Features *f, const History *h, const HiredTick *a, const HiredTick *b)
{
    f->a=quantize(a->mix)/65536.f;
    f->b=quantize(b->mix)/65536.f;
    float va=variance(a), vb=variance(b);
    f->x[0]=1.f;
    f->x[4]=(vb-va)/(va+vb+1.f/256);
    f->x[5]=fabsf(f->a-f->b);
    for (unsigned i=0; i<3; ++i) {
        float recent=h->delta[i]/(h->scale[i]+1.f/64);
        f->x[1+i]=recent;
        f->x[6+i]=recent*f->x[4];
        f->x[9+i]=recent*f->x[5];
    }
}

void advance(History *h, const Features *f, unsigned bit)
{
    static const float rate[3]={1.f/4, 1.f/32, 1.f/256};
    float ea=f->a-(float)bit, eb=f->b-(float)bit;
    float delta=eb*eb-ea*ea;
    for (unsigned i=0; i<3; ++i) {
        h->delta[i]+=rate[i]*(delta-h->delta[i]);
        h->scale[i]+=rate[i]*(fabsf(delta)-h->scale[i]);
    }
}

/* Select by bits to preserve the entire old value, including signed zero. */
static inline float select_bits(float old, float next, uint32_t take)
{
    uint32_t before, after;
    memcpy(&before, &old, sizeof before);
    memcpy(&after, &next, sizeof after);
    uint32_t value=(before & ~take) | (after & take);
    memcpy(&old, &value, sizeof old);
    return old;
}

static inline float masked(const Features *f, unsigned i, unsigned mask)
{
    static const unsigned required[12]={0,1,1,1,2,2,3,3,3,3,3,3};
    uint32_t take=0u-(uint32_t)((mask & required[i])==required[i]);
    return select_bits(0.f, f->x[i], take);
}

Decision decide(const Policy *p, const Features *f, unsigned mask)
{
    float logit=0.f;
    for (unsigned i=0; i<12; ++i) logit+=p->w[i]*masked(f,i,mask);
    float trust=1.f/(1.f+expf(-clip(logit,-12.f,12.f)));
    return (Decision){trust*f->a+(1.f-trust)*f->b, trust};
}

void adapt(Policy *p, const Features *f, Decision d, unsigned bit, unsigned mask, int frozen)
{
    float slope=((float)bit-d.mix)/(d.mix*(1.f-d.mix))
                *(f->a-f->b)*d.trust*(1.f-d.trust);
    uint32_t take=0u-(uint32_t)(!frozen);
    for (unsigned i=0; i<12; ++i) {
        float grad=slope*masked(f,i,mask);
        /* Keep the full AdaGrad calculation in every arm, including frozen. */
        volatile float g2=p->g2[i]+grad*grad;
        volatile float w=clip(p->w[i]+.25f*grad/sqrtf(1.f+g2),-4.f,4.f);
        p->g2[i]=select_bits(p->g2[i], g2, take);
        p->w[i]=select_bits(p->w[i], w, take);
    }
}
