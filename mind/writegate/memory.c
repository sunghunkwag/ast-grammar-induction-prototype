/* Keep the frozen emission, learner, proposal and neutral update functions. */
#define mind_observe original_observe
#include "../core/mind.c"
#undef mind_observe
#include <math.h>

extern unsigned path_id, bank_id, tick_id;
static Vec history[25][2][64][MAX_WIDTH];

static inline Vec normalize(Vec v)
{
    return v/sqrtf(1.f+dot(v,v));
}

static inline void write_gate(Learner *l, Signal *signal, Signal *residents,
                              float error, int elected, const Vec *delayed)
{
    static const float a[5]={1.f,.5f,1.5f,1.f,1.f};
    static const float b[5]={0.f,0.f,0.f,-1.f,1.f};
    static const float d[5]={0.f,-2.f,2.f,-2.f,2.f};
    unsigned pair=path_id%5, group=path_id/5;
    unsigned ear=l->program.ear;
    Vec u=signal->heard;
    if (group>=3)
        u=(ear && tick_id>=64) ? delayed[ear-1] : (Vec){0,0,0,0};
    Vec x=normalize(signal->voice), z=normalize(u);
    float gain=clip(a[pair]+b[pair]*dot(x,x)+d[group]*dot(x,z),0.f,2.f);

    Vec *cell=&l->memory[signal->address];
    Vec old=*cell;
    learn(l,signal,residents,error,elected);
    /* Modulate the actual bounded delta, leaving all other local updates intact. */
    if (gain!=1.f) *cell=bounded(old+gain*(*cell-old));
}

static uint32_t gated_observe(Mind *m, Tick *t, unsigned bit, const Vec *delayed)
{
    World *w=&m->world[m->current];
    float y=(float)bit, baseline=(y-t->p)*(y-t->p);
    for (unsigned i=m->width;i--;) {
        Neuron *n=&w->neuron[i];
        float e=y-t->resident[i].p;
        write_gate(&n->pair[n->active],&t->resident[i],t->resident,e,1,delayed);
        write_gate(&n->pair[1-n->active],&t->trial[i],t->resident,y-t->trial[i].p,0,delayed);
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
            memcpy(m->archive[i],&n->pair[n->active].program,8);
            propose(w,i);
        }
    }
    return 2*m->width;
}

uint32_t mind_observe(Mind *m, Tick *t, unsigned bit)
{
    if (path_id>=25 || bank_id>=2 || tick_id>=1600) return 0;
    Vec *delayed=history[path_id][bank_id][tick_id%64];
    uint32_t steps=path_id ? gated_observe(m,t,bit,delayed) : original_observe(m,t,bit);
    /* All listeners have consumed the old ring slot. Save the pre-reveal
       resident voices by speaker index, even if an election just occurred. */
    for (unsigned i=0;i<m->width;++i) delayed[i]=t->resident[i].voice;
    ++bank_id;
    return steps;
}
