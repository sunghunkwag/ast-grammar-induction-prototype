/* Supplementary worker. Include the frozen tick implementation in this
   translation unit and vary only whether rewrite() applies its proposals. */
#define main ordinary_worker
#include "worker.c"
#undef main

int main(void)
{
    if (box_enter()) _exit(1);
    uint32_t h[4],ack[2]={0x4d494e44u,sizeof s};
    READ(h);
    if (h[0]!=ack[0] || h[2]!=WIDTH || h[3]!=sizeof s) _exit(3);
    READ(s);
    if (!valid(h[1]) || s.twin.branch || s.visits!=36) _exit(5);
    SEND(ack);
    int configured=0, started=0, keep=0;
    unsigned promoted=0, fresh=0;
    for (;;) {
        unsigned char cmd;
        READ(cmd);
        if (cmd=='Q') _exit(0);
        if (cmd=='F' && !configured) {
            unsigned x[2];
            READ(x);
            if (x[0]>RESIDUAL || x[1]>1 || !twin_fork(&s.twin,0)) _exit(9);
            s.arm=x[0];
            keep=x[1];
            configured=1;
        } else if (cmd=='W' && configured && !started) {
            unsigned w,price=5504;
            READ(w);
            start(w);
            started=1;
            SEND(price);
            SEND(s.address);
            if (!keep) s.gen.arm=JOINT;
        } else if (cmd=='P' && started && fresh<1600) {
            forecast(&s.twin,&o);
            SEND(o.q);
            READ(cmd);
            if (cmd!='0' && cmd!='1') _exit(7);
            World *w=&s.twin.a.base.world[s.twin.a.base.current];
            unsigned live[WIDTH];
            for (unsigned i=1;i<WIDTH;++i) live[i]=w->neuron[i].active;
            unsigned steps=observe(cmd-'0');
            ++fresh;
            if (fresh>BLOCK && fresh%BLOCK==0)
                for (unsigned i=1;i<WIDTH;++i)
                    promoted+=live[i]!=w->neuron[i].active;
            SEND(steps);
        } else if (cmd=='L' && fresh==1600) {
            unsigned stats[]={s.blocks,s.sampled,s.gen.proposals,promoted};
            SEND(stats);
        } else _exit(11);
    }
}
