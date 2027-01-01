#include "mind.h"
#include "box.h"
#include <unistd.h>
#include <string.h>
#define MUST(test) do { if (!(test)) _exit(__LINE__); } while(0)
static Mind a,b;
static Tick ta,tb;
static void feed(Mind *m, Tick *t, unsigned x)
{
    for (int bit=7;bit>=0;bit--) {
        MUST(mind_predict(m,t)>0);
        MUST(mind_observe(m,t,(x>>bit)&1u)==m->width*2);
    }
}
int main(void)
{
    MUST(box_enter()==0);
    MUST(mind_init(&a,41,8) && mind_world(&a,0));
    MUST(!mind_world(&a,WORLDS));
    unsigned char buf[512];
    MUST(read(0,buf,sizeof buf)==sizeof buf);
    feed(&a,&ta,buf[0]);
    /* No publication is possible in the first eight ticks. */
    b=a;
    MUST(mind_world(&b,1));
    MUST(b.world[1].neuron[3].pair[0].program.tap[0]==1);
    for (unsigned k=1;k<sizeof buf;k++) feed(&a,&ta,buf[k]);
    MUST(a.publications==16 && a.world[0].changes>0);
    b=a;
    MUST(mind_world(&a,1));
    MUST(!memcmp(&a.world[0],&b.world[0],sizeof(World)));
    for (unsigned i=0;i<a.width;i++) {
        const Learner *l=&a.world[1].neuron[i].pair[0];
        MUST(!memcmp(&l->program,a.archive[i],8));
        for (int j=0;j<CELLS;j++)
            for (int k=0;k<4;k++) MUST(l->memory[j][k]==0);
    }
    feed(&a,&ta,buf[1]);
    MUST(mind_world(&a,0));
    MUST(mind_predict(&a,&ta)==mind_predict(&b,&tb));
    MUST(!memcmp(&a.world[0],&b.world[0],sizeof(World)));

    /* Chain 0 -> 1 -> 2. Only change the decoder at 2. Its own reply must
       reach 1, but must have no effect on 0 at the same tick. */
    MUST(mind_init(&a,13,3) && mind_world(&a,0));
    for (int i=0;i<3;i++) {
        Learner *l=&a.world[0].neuron[i].pair[0];
        l->program.ear=(uint8_t)i;
        l->ear=(Vec){.25f,.25f,.25f,.25f};
    }
    b=a;
    b.world[0].neuron[2].pair[0].decoder*=-1.f;
    MUST(mind_predict(&a,&ta)==mind_predict(&b,&tb));
    mind_observe(&a,&ta,1); mind_observe(&b,&tb,1);
    MUST(!memcmp(&a.world[0].neuron[0],&b.world[0].neuron[0],sizeof(Neuron)));
    MUST(memcmp(&a.world[0].neuron[1],&b.world[0].neuron[1],sizeof(Neuron)));
    MUST(mind_valid(&a,13,3));
    a.world[0].neuron[1].pair[0].program.ear=2;
    MUST(!mind_valid(&a,13,3));
    _exit(0);
}
