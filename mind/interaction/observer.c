/* Expose only predictions and current resident signals from the frozen worker. */
#define main frozen_main
#include "../fusion/worker.c"
#undef main

_Static_assert(WIDTH==8 && PACKET==12, "unexpected fusion wire shape");
_Static_assert(sizeof(float)==4 && sizeof(Vec)==16, "expected binary32 voices");

int main(void)
{
    if (box_enter()) _exit(1);
    uint32_t h[4],ack[2]={0x4d494e44u,sizeof s};
    READ(h);
    if (h[0]!=ack[0] || h[2]!=WIDTH || h[3]!=sizeof s) _exit(3);
    READ(s);
    if (!valid(h[1]) || s.twin.branch || s.visits!=36) _exit(5);
    SEND(ack);
    unsigned started=0, fresh=0;
    for (;;) {
        unsigned char cmd;
        READ(cmd);
        if (cmd=='Q') _exit(0);
        if (cmd=='W' && !started) {
            uint32_t world,price=5504;
            READ(world);
            if (world!=9 || !twin_fork(&s.twin,0)) _exit(9);
            s.arm=POOL;
            start(world);
            started=1;
            SEND(price);
        } else if (cmd=='P' && started && fresh<8192) {
            float p[2*WIDTH];
            Vec x[2*WIDTH];
            forecast(&s.twin,&o);
            for (unsigned i=0;i<WIDTH;++i) {
                p[i]=o.a.original.resident[i].p;
                p[WIDTH+i]=o.b.original.resident[i].p;
                x[i]=o.a.x[i];
                x[WIDTH+i]=o.b.x[i];
            }
            SEND(o.q);
            SEND(p);
            SEND(x);
            READ(cmd);
            if (cmd!='0' && cmd!='1') _exit(7);
            uint32_t steps=observe(cmd-'0');
            SEND(steps);
            ++fresh;
        } else _exit(11);
    }
}
