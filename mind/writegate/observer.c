/* One restored donor forks into 25 private, independently evolving recipients. */
unsigned path_id, bank_id, tick_id;
#define main frozen_main
#include "../build/writegate_base.h"
#undef main

_Static_assert(WIDTH==8 && PACKET==12, "unexpected fusion packet");
_Static_assert(sizeof paths + sizeof outputs < 240u*1024*1024, "path storage exceeds budget");

int main(void)
{
    if (box_enter()) _exit(1);
    path_id=0;
    uint32_t h[4],ack[2]={0x4d494e44u,sizeof s};
    READ(h);
    if (h[0]!=ack[0] || h[2]!=WIDTH || h[3]!=sizeof s) _exit(3);
    READ(s);
    if (!valid(h[1]) || s.twin.branch || s.visits!=36) _exit(5);
    SEND(ack);
    unsigned started=0;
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
            for (unsigned j=1;j<25;++j)
                memcpy(&paths[j],&paths[0],sizeof paths[0]);
            started=1;
            SEND(price);
        } else if (cmd=='P' && started && tick_id<1600) {
            uint16_t packet[PACKET+24];
            for (path_id=0;path_id<25;++path_id) {
                forecast(&s.twin,&o);
                if (!path_id) memcpy(packet,o.q,sizeof o.q);
                else packet[PACKET+path_id-1]=o.q[0];
            }
            SEND(packet);
            READ(cmd);
            if (cmd!='0' && cmd!='1') _exit(7);
            uint32_t steps=0;
            for (path_id=0;path_id<25;++path_id) {
                bank_id=0;
                unsigned count=observe(cmd-'0');
                if (bank_id!=2 || count!=32) _exit(8);
                steps+=count;
            }
            ++tick_id;
            SEND(steps);
        } else _exit(11);
    }
}
