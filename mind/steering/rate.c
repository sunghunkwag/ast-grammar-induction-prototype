#include "rate.h"
#include <math.h>

/* A private bank for each context. Only the selected update index crosses
   the boundary to a newly initialized bank. */
static const float decay[4]={.985f,1.f,.9375f,.75f};
static const float step[4]={1.f,.25f,2.f,.0625f};
static uint16_t shadow[LAWS];

int valid_rates(const Rates *r)
{
    if (r->selected>=LAWS) return 0;
    for (unsigned i=0;i<LAWS;i++)
        for (unsigned k=0;k<MAPS;k++)
            if (!(fabsf(r->trust[i][k])<=8)) return 0;
    return 1;
}

int valid_ranking(const Ranking *r)
{
    if (r->phase>=WINDOW || r->selected>=LAWS || r->gain[0]!=0) return 0;
    for (unsigned i=0;i<LAWS;i++) if (!isfinite(r->gain[i])) return 0;
    return 1;
}

static void with_law(Frame *to, const Frame *from, const Rates *r, unsigned law)
{
    *to=*from;
    if (!law) return;
    for (unsigned k=0;k<MAPS;k++)
        to->weight[k]=from->support[k]*expf(r->trust[law][k])/from->distance[k];
    bucketize(to);
}

void apply_rate(Frame *to, const Frame *from, const Rates *r)
{
    with_law(to,from,r,r->selected);
}

void rank_forecasts(const Rates *r, Input in)
{
    Policy original=initial();
    Frame alternate;
    Input alt={in.m,in.t,&alternate};
    for (unsigned i=0;i<LAWS;i++) {
        with_law(&alternate,in.f,r,i);
        shadow[i]=steer(alt,&original.skill);
    }
}

void rank_observe(Ranking *r, unsigned bit)
{
    double base=bit ? shadow[0] : 65536-shadow[0];
    for (unsigned i=1;i<LAWS;i++) {
        double q=bit ? shadow[i] : 65536-shadow[i];
        r->gain[i]+=log2(q/base);
    }
    if (++r->phase!=WINDOW) return;
    r->phase=0;
    r->selected=0;
    double best=1;
    for (unsigned i=1;i<LAWS;i++) {
        if (r->gain[i]>best) {
            best=r->gain[i];
            r->selected=i;
        }
    }
}

void update_rates(Rates *r, const Frame *from, unsigned bit)
{
    float base=from->base/65536.f;
    for (unsigned k=0;k<MAPS;k++) {
        float p=from->local[k];
        float advantage=logf(bit ? p/base : (1.f-p)/(1.f-base));
        for (unsigned i=0;i<LAWS;i++) {
            float x=decay[i/4]*r->trust[i][k]+step[i%4]*advantage;
            r->trust[i][k]=x < -8.f ? -8.f : (x>8.f ? 8.f : x);
        }
    }
}
