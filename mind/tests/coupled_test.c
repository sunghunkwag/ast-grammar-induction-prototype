#include "net.h"
#include <assert.h>
#include <math.h>
#include <string.h>

static Layer l, pre;
static Output o;
static Pass p;
static void close_enough(double a, double b)
{
    assert(fabs(a-b)<1e-6);
}
static double objective(double w)
{
    return -log1p(exp(-(log(3.)+w*.125)));
}
int main(void)
{
    layer_init(&l);
    assert(layer_valid(&l));
    o.q[0]=49152;
    for (unsigned i=0;i<WIDTH;++i) {
        o.a.original.resident[i].p=.5f;
        o.b.original.resident[i].p=.5f;
    }
    o.a.original.resident[0].p=.75f;
    o.a.x[1][2]=.5f;
    o.b.x[7][1]=.125f;
    listen(&l,0,&o,&p);
    for (unsigned j=0;j<COUNT;++j) assert(p.q[j]==49152);
    close_enough(p.f[0].scalar[OWN],.125);
    close_enough(p.f[0].scalar[OWN+14],.5*.125*.125);
    close_enough(p.f[1].scalar[OWN],0.);
    close_enough(p.f[2].scalar[OWN],0.);
    double grad=(objective(.0001)-objective(-.0001))/.0002;
    close_enough(grad,.25*.125);
    update_layer(&l,0,&p,1,0,0);
    close_enough(l.head[0].w.scalar[OWN],.02*grad/sqrt(1+grad*grad));
    close_enough(l.head[5].w.scalar[OWN],.5*grad*p.inv[0]);
    close_enough(l.head[10].w.scalar[OWN],grad*p.inv[0]);
    for (unsigned k=0;k<COUNT;k+=GROUP)
        assert(!l.head[k+1].w.scalar[OWN] && !l.head[k+2].w.scalar[OWN]);
    for (unsigned i=1;i<64;++i) {
        listen(&l,0,&o,&p);
        assert(!p.f[2].scalar[OWN]);
        update_layer(&l,0,&p,1,0,0);
    }
    listen(&l,0,&o,&p);
    close_enough(p.f[2].scalar[OWN],.125);
    listen(&l,1,&o,&p);
    close_enough(p.f[2].scalar[OWN],0.);
    layer_fork(&l);
    listen(&l,0,&o,&p);
    close_enough(p.f[2].scalar[OWN],0.);
    pre=l;
    update_layer(&l,0,&p,0,1,1);
    assert(!memcmp(&pre,&l,sizeof l));
    update_layer(&l,0,&p,0,1,0);
    for (unsigned j=0;j<COUNT;j+=GROUP) {
        assert(!memcmp(&pre.head[j+4],&l.head[j+4],sizeof(Readout)));
        assert(pre.head[j+3].w.scalar[0]==0 && l.head[j+3].w.scalar[0]!=0);
        assert(!pre.head[j].sum.scalar[0] && pre.head[j].w.scalar[0]!=0);
    }
    close_enough(l.head[10].w.scalar[OWN],.99*pre.head[10].w.scalar[OWN]-
                 p.prob[10]*p.inv[0]*.125);
    assert(layer_valid(&l));
    l.head[0].w.scalar[0]=NAN;
    assert(!layer_valid(&l));
    l=pre;
    l.head[1].w.scalar[OWN]=.2f;
    assert(!layer_valid(&l));
    return 0;
}
