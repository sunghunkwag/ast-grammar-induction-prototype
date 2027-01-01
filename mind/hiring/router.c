#include "router.h"
#include <math.h>
#include <string.h>

#define ROUTER_MAGIC 0x48525201u
typedef uint32_t Mask __attribute__((vector_size(16)));

static unsigned base_mode(uint32_t arm)
{
    return arm==RULE_ONLY || arm==COLD;
}

int hired_init(Hired *h, uint32_t seed, uint32_t width)
{
    /* Zero the entire serialized tail, including alignment padding. */
    memset((unsigned char *)h + sizeof h->base, 0, sizeof *h - sizeof h->base);
    if (!mind_init(&h->base, seed, width)) return 0;
    h->arm=FULL;
    h->magic=ROUTER_MAGIC;
    return 1;
}

int hired_valid(const Hired *h, uint32_t seed, uint32_t width)
{
    if (h->magic!=ROUTER_MAGIC || h->arm>COLD || h->base.mode!=base_mode(h->arm))
        return 0;
    for (unsigned j=0; j<4; ++j)
        for (unsigned k=0; k<4; ++k) {
            float a=h->live.row[j][k];
            if (!isfinite(a) || a < -2.f || a > 2.f) return 0;
        }
    return mind_valid(&h->base, seed, width);
}

int hired_fork(Hired *h, uint32_t arm)
{
    if (h->magic!=ROUTER_MAGIC || arm>COLD) return 0;
    h->arm=arm;
    h->base.mode=base_mode(arm);
    if (arm==LOCAL || arm==COLD) memset(&h->live, 0, sizeof h->live);
    return 1;
}

static inline float dot(Vec a, Vec b)
{
    Vec c=a*b;
    return (c[0]+c[1])+(c[2]+c[3]);
}

uint16_t hired_predict(const Hired *h, HiredTick *t)
{
    t->legacy=mind_predict(&h->base, &t->original);
    const World *world=&h->base.world[h->base.current];
    float vote=0.f, total=0.f;
    for (unsigned i=0; i<h->base.width; ++i) {
        const Signal *s=&t->original.resident[i];
        Vec x=s->voice/sqrtf(1.f+dot(s->voice, s->voice));
        t->x[i]=x;
        Vec mx;
        for (unsigned j=0; j<4; ++j) mx[j]=dot(h->live.row[j], x);
        /* ||x|| < 1 and |M_jk| <= 2 imply |x^T M x| <= 8. */
        float w=world->neuron[i].hire*expf(dot(x, mx));
        t->weight[i]=w;
        vote+=w*s->p;
        total+=w;
    }
    t->mix=vote/total;
    for (unsigned i=0; i<h->base.width; ++i) t->weight[i]/=total;
    float q=t->mix*65536.f+.5f;
    uint16_t routed=(uint16_t)(q<1.f ? 1.f : (q>65535.f ? 65535.f : q));
    unsigned legacy=0u-(unsigned)(h->arm==LEGACY);
    return (uint16_t)((legacy & t->legacy) | (~legacy & routed));
}

uint32_t hired_observe(Hired *h, HiredTick *t, unsigned bit)
{
    /* The bounded core readout keeps the mixture strictly inside (0,1).
       Differentiate the log likelihood of the unquantized mixture. */
    float factor=((float)bit-t->mix)/(t->mix*(1.f-t->mix));
    Rule grad={0};
    for (unsigned i=0; i<h->base.width; ++i) {
        float scale=t->weight[i]*(t->original.resident[i].p-t->mix)*factor;
        Vec x=t->x[i];
        for (unsigned j=0; j<4; ++j) grad.row[j]+=scale*(x[j]*x);
    }
    const Vec hi={2,2,2,2}, lo={-2,-2,-2,-2};
    uint32_t enabled=0u-(uint32_t)(h->arm!=FROZEN);
    Mask mask={enabled,enabled,enabled,enabled};
    for (unsigned j=0; j<4; ++j) {
        Vec old=h->live.row[j];
        Vec next=old+.0625f*grad.row[j];
        /* The volatile round trip forces the same computation even in a
           specialized frozen caller. Bit selection preserves signed zero. */
        volatile Vec paid=__builtin_ia32_maxps(lo, __builtin_ia32_minps(hi, next));
        h->live.row[j]=(Vec)(((Mask)paid & mask) | ((Mask)old & ~mask));
    }
    /* The base sees its own vote, signals and replies in every arm. */
    return mind_observe(&h->base, &t->original, bit);
}
