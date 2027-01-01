/* Observe the registered coupled learner without changing its predictions or state. */
#include "../build/predictive_kernel.h"

_Static_assert(PACKET+COUNT==27 && WIDTH==8 && RES==16, "unexpected signal layout");
_Static_assert(sizeof(Vec)==16 && COST==14752, "unexpected voice or program size");

static int donor_state(unsigned seed)
{
    if (!valid(seed) || !layer_valid(&layer) || s.twin.branch || s.visits!=36)
        return 0;
    for (unsigned w=0;w<WORLDS;++w) {
        unsigned visits=w<9 ? 4 : 0;
        const World *a=&s.twin.a.base.world[w], *b=&s.twin.b.base.world[w];
        if (s.lib.visits[w]!=visits || a->ticks!=visits*VISIT || b->ticks!=visits*VISIT)
            return 0;
        if (!visits && (a->rng || b->rng)) return 0;
    }
    return 1;
}

int main(void)
{
    if (box_enter()) _exit(1);
    uint32_t h[4],ack[2]={0x4d494e44u,sizeof s+sizeof layer};
    READ(h);
    if (h[0]!=ack[0] || h[2]!=WIDTH || h[3]!=ack[1]) _exit(3);
    READ(s);
    READ(layer);
    if (!donor_state(h[1])) _exit(5);
    SEND(ack);
    unsigned w=WORLDS,tick=0;
    for (;;) {
        unsigned char cmd;
        READ(cmd);
        if (cmd=='Q') _exit(0);
        if (cmd=='W' && w==WORLDS) {
            READ(w);
            if (w!=9 || !twin_fork(&s.twin,0)) _exit(9);
            layer_fork(&layer);
            s.arm=POOL;
            start(w);
            uint32_t price=COST;
            SEND(price);
        } else if (cmd=='P' && w==9 && tick<1600) {
            predict_all();
            uint16_t packet[PACKET+COUNT];
            memcpy(packet,o.q,sizeof o.q);
            memcpy(packet+PACKET,pass.q,sizeof pass.q);
            Vec x[RES];
            memcpy(x,o.a.x,WIDTH*sizeof(Vec));
            memcpy(x+WIDTH,o.b.x,WIDTH*sizeof(Vec));
            SEND(packet);
            SEND(x);
            READ(cmd);
            if (cmd!='0' && cmd!='1') _exit(7);
            uint32_t steps=reveal(cmd-'0');
            if (steps!=32) _exit(8);
            SEND(steps);
            ++tick;
        } else if (cmd=='S') {
            SEND(s);
            SEND(layer);
        } else _exit(11);
    }
}
