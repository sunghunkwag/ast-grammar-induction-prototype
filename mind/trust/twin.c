#include "twin.h"
#include <math.h>
#include <string.h>

#define VERSION 0x54525301u
static const unsigned masks[HEADS]={3,1,2,0,3,3};

int twin_init(Twin *m,unsigned seed)
{
    memset(m,0,sizeof *m);
    m->magic=VERSION;
    return hired_init(&m->a,seed,WIDTH) && hired_init(&m->b,seed,WIDTH)
        && hired_fork(&m->b,COLD);
}

int twin_valid(const Twin *m,unsigned seed)
{
    if (m->magic!=VERSION || m->branch>2 || m->replay>4 || m->fresh>1600 ||
        (m->replay && !m->branch) || (!m->replay && m->fresh) ||
        m->a.arm!=FULL || m->b.arm!=COLD ||
        !hired_valid(&m->a,seed,WIDTH) || !hired_valid(&m->b,seed,WIDTH) ||
        m->a.base.current!=m->b.base.current || m->a.base.lived!=m->b.base.lived)
        return 0;
    for (unsigned j=0; j<HEADS; ++j)
        for (unsigned k=0; k<12; ++k) {
            float g=m->policy[j].g2[k];
            if (!(fabsf(m->policy[j].w[k])<=4.f && isfinite(g) && g>=0.f)) return 0;
        }
    for (unsigned w=0; w<WORLDS; ++w) {
        for (unsigned j=0; j<3; ++j) {
            const History *h=&m->history[w];
            if (!(fabsf(h->delta[j])<=1.f && h->scale[j]>=0.f && h->scale[j]<=1.f)) return 0;
        }
        for (unsigned k=0;k<16;++k)
            if (!(fabsf(m->private_rule[w].row[k/4][k%4])<=2.f)) return 0;
    }
    return 1;
}

int twin_fork(Twin *m,unsigned replay)
{
    if (m->branch || replay>4 || (replay && m->a.base.lived)) return 0;
    m->branch=1;
    m->replay=replay;
    /* Only the learned coefficients transfer, never a donor optimizer. */
    for (unsigned j=0;j<HEADS;++j)
        memset(m->policy[j].g2,0,sizeof m->policy[j].g2);
    memset(&m->policy[4],0,sizeof(Policy));
    m->policy[5]=m->policy[0];
    return 1;
}

int twin_world(Twin *m,unsigned w)
{
    unsigned old=m->a.base.current;
    if (w>=WORLDS || (m->branch==1 && m->a.base.world[w].rng) ||
        (m->branch==2 && old!=w)) return 0;
    if (m->branch) m->branch=2;
    if (old<WORLDS) m->private_rule[old]=m->b.live;
    m->b.live=m->private_rule[w];
    return mind_world(&m->a.base,w) && mind_world(&m->b.base,w);
}

void forecast(const Twin *m,Output *o)
{
    o->q[7]=hired_predict(&m->a,&o->a);
    o->q[8]=hired_predict(&m->b,&o->b);
    features(&o->input,&m->history[m->a.base.current],&o->a,&o->b);
    for (unsigned j=0;j<HEADS;++j) {
        o->d[j]=decide(&m->policy[j],&o->input,masks[j]);
        o->q[j]=quantize(o->d[j].mix);
    }
    o->q[6]=quantize(.5f*(o->input.a+o->input.b));
    o->q[9]=o->a.legacy;
    o->q[10]=o->b.legacy;
    o->q[11]=quantize(o->d[0].trust);
}

static unsigned learn(Twin *m,Output *o,unsigned a,unsigned b,int replay)
{
    for (unsigned j=0;j<HEADS;++j)
        adapt(&m->policy[j],&o->input,o->d[j],a,masks[j],replay || (m->branch && j==5));
    /* Replay paths may have different labels. Retain no joint evidence from them. */
    History *history=&m->history[m->a.base.current];
    History next=*history;
    advance(&next,&o->input,a);
    if (!replay) *history=next;
    unsigned steps=hired_observe(&m->a,&o->a,a);
    return steps+hired_observe(&m->b,&o->b,b);
}

unsigned disclose(Twin *m,Output *o,unsigned bit)
{
    if (m->replay && m->fresh>=1600) return 0;
    unsigned steps=learn(m,o,bit,bit,0);
    if (!m->replay) return steps;
    unsigned k=m->fresh++;
    m->past[k/8]|=bit<<(7-k%8);
    unsigned n=m->fresh;
    if (n%64==0 && n<1600) {
        unsigned count=768*m->replay;
        for (unsigned i=0;i<count;++i) {
            unsigned j=(i+n-count%n)%n;
            unsigned l=n-64+i%64;
            forecast(m,o);
            steps+=learn(m,o,(m->past[j/8]>>(7-j%8))&1u,
                         (m->past[l/8]>>(7-l%8))&1u,1);
        }
    }
    return steps;
}
