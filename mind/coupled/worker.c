/* Keep the original base generation and private learning byte-for-byte. */
#define main fusion_main
#include "../fusion/worker.c"
#undef main
#include "net.h"
static Layer layer;
static Pass pass;
_Static_assert(sizeof s+sizeof layer<16*1024*1024,"snapshot exceeds limit");

static void predict_all(void)
{
    forecast(&s.twin,&o);
    listen(&layer,s.twin.a.base.current,&o,&pass);
}

/* Same replay schedule as fusion. There is no common label on replay ticks. */
static unsigned reveal(unsigned bit)
{
    Twin *m=&s.twin;
    if (m->replay && m->fresh>=1600) _exit(8);
    update_layer(&layer,m->a.base.current,&pass,bit,m->branch!=0,0);
    unsigned steps=advance_tick(bit,bit,0);
    if (!m->replay) return steps;
    unsigned k=m->fresh++;
    m->past[k/8]|=bit<<(7-k%8);
    unsigned n=m->fresh;
    if (n%64==0 && n<1600) {
        unsigned count=768*m->replay;
        for (unsigned i=0;i<count;++i) {
            unsigned j=(i+n-count%n)%n,l=n-64+i%64;
            unsigned a=(m->past[j/8]>>(7-j%8))&1u,b=(m->past[l/8]>>(7-l%8))&1u;
            predict_all();
            update_layer(&layer,m->a.base.current,&pass,a,1,1);
            steps+=advance_tick(a,b,1);
        }
    }
    return steps;
}

int main(void)
{
    if (box_enter()) _exit(1);
    Twin *m=&s.twin;
    uint32_t h[4],ack[2]={0x4d494e44u,sizeof s+sizeof layer};
    READ(h);
    if (h[0]!=ack[0] || h[2]!=WIDTH) _exit(3);
    if (h[3]) {
        if (h[3]!=ack[1]) _exit(4);
        READ(s);
        READ(layer);
        if (!valid(h[1]) || !layer_valid(&layer)) _exit(5);
    } else {
        s.arm=JOINT;
        s.version=VERSION_CODE;
        layer_init(&layer);
        if (!twin_init(m,h[1])) _exit(6);
    }
    SEND(ack);
    int started=0;
    for (;;) {
        unsigned char cmd;
        READ(cmd);
        if (cmd=='Q') _exit(0);
        if (cmd=='F' && !started) {
            uint32_t params[2];
            READ(params);
            s.arm=params[0];
            if ((s.arm!=JOINT && s.arm!=POOL && s.arm!=PRIVATE) ||
                (params[1] && s.arm==POOL) || !twin_fork(m,params[1])) _exit(9);
            layer_fork(&layer);
        } else if (cmd=='J') {
            uint32_t counters[2]={m->replay,m->fresh};
            SEND(counters);
        } else if (cmd=='W') {
            unsigned w;
            READ(w);
            start(w);
            started=1;
            uint32_t price=COST;
            SEND(price);
            SEND(s.address);
            SEND(s.gen.prior);
        } else if (cmd=='P' && started) {
            predict_all();
            uint16_t packet[PACKET+COUNT];
            memcpy(packet,o.q,sizeof o.q);
            memcpy(packet+PACKET,pass.q,sizeof pass.q);
            SEND(packet);
            READ(cmd);
            if (cmd!='0' && cmd!='1') _exit(7);
            unsigned steps=reveal(cmd-'0');
            SEND(steps);
        } else if (cmd=='S') {
            SEND(s);
            SEND(layer);
        } else if (cmd=='M') {
            for (unsigned i=0;i<COUNT;++i)
                io(layer.head[i].w.scalar,DIM*sizeof(float),1);
        } else if (cmd=='K') {
            SEND(s.lib.policy);
        } else if (cmd=='G') {
            SEND(m->policy);
        } else if (cmd=='L') {
            unsigned ledger[]={s.visits,s.blocks,s.sampled,s.gen.proposals,s.gen.changes};
            SEND(ledger);
        } else _exit(11);
    }
}
