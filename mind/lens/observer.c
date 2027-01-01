/* Exhaustive observer. No policy, updates, labels or feedback from the judge. */
#include "twin.h"
#include <math.h>

static float dot4(Vec a, Vec b)
{
    Vec v=a*b;
    return (v[0]+v[1])+(v[2]+v[3]);
}

void masks(const Twin *m, const Output *o, uint16_t q[256])
{
    const World *w=&m->a.base.world[m->a.base.current];
    float total=0, weighted[WIDTH][2];
    for (unsigned i=0;i<WIDTH;++i) {
        const Neuron *n=&w->neuron[i];
        Vec x=o->a.x[i], mx;
        for (unsigned k=0;k<4;++k) mx[k]=dot4(m->a.live.row[k],x);
        float hire=n->hire*expf(dot4(x,mx));
        total+=hire;
        for (unsigned j=0;j<2;++j) {
            Vec voice=(j ? &o->b : &o->a)->original.resident[i].voice;
            float z=dot4(n->pair[n->active].decoder,voice);
            weighted[i][j]=hire*(.5f+.5f*z/(1.f+fabsf(z)));
        }
    }
    for (unsigned mask=0;mask<256;++mask) {
        float sum=0;
        for (unsigned i=0;i<WIDTH;++i) sum+=weighted[i][(mask>>i)&1];
        q[mask]=quantize(sum/total);
    }
}
