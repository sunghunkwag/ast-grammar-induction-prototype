/* Recompute heads on a shared trajectory. Only the delayed partner varies. */
#include "../build/lagcheck_kernel.h"
static Layer alt[4];
static Pass tmp[4];

static unsigned sample(uint32_t *seed)
{
    uint32_t v=*seed;
    v^=v<<13;
    v^=v>>17;
    v^=v<<5;
    *seed=v;
    return 1+(v>>26);
}

static void condition(unsigned w, unsigned tick, unsigned lag)
{
    const Delay *d=&layer.private[w];
    unsigned pos=d->pos;
    if (tick>=64) {
        for (unsigned i=0;i<RES;++i) {
            float sum=0.f;
            for (unsigned j=0;j<64;++j) sum+=d->h[j][i];
            alt[0].private[w].h[pos][i]=pass.f[0].scalar[1+RES+i];
            alt[1].private[w].h[pos][i]=d->h[(pos+63)%64][i];
            alt[2].private[w].h[pos][i]=sum/64.f;
            alt[3].private[w].h[pos][i]=d->h[(pos+64-lag)%64][i];
        }
    }
    for (unsigned k=0;k<4;++k) listen(&alt[k],w,&o,&tmp[k]);
    /* update_layer writes over the oldest ring slot on disclosure. */
}

int main(void)
{
    if (box_enter()) _exit(1);
    uint32_t h[4],ack[2]={0x4d494e44u,sizeof s+sizeof layer};
    READ(h);
    if (h[0]!=ack[0] || h[2]!=WIDTH || h[3]!=ack[1]) _exit(3);
    READ(s);
    READ(layer);
    if (!valid(h[1]) || !layer_valid(&layer) || s.twin.branch || s.visits!=36) _exit(5);
    SEND(ack);
    uint32_t rng=h[1]^0x9e3779b9u;
    unsigned w=WORLDS, tick=0;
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
            for (unsigned k=0;k<4;++k) alt[k]=layer;
            uint32_t price=COST;
            SEND(price);
        } else if (cmd=='P' && w==9 && tick<1600) {
            predict_all();
            condition(w,tick,sample(&rng));
            uint16_t packet[PACKET+COUNT+4*RULES];
            memcpy(packet,o.q,sizeof o.q);
            memcpy(packet+PACKET,pass.q,sizeof pass.q);
            for (unsigned k=0;k<4;++k)
                for (unsigned m=0;m<RULES;++m) {
                    unsigned j=GROUP*m+2;
                    if (tick<64 && tmp[k].q[j]!=pass.q[j]) _exit(12);
                    packet[PACKET+COUNT+k*RULES+m]=tmp[k].q[j];
                }
            SEND(packet);
            READ(cmd);
            if (cmd!='0' && cmd!='1') _exit(7);
            for (unsigned k=0;k<4;++k) update_layer(&alt[k],w,&tmp[k],cmd-'0',1,0);
            unsigned steps=reveal(cmd-'0');
            SEND(steps);
            ++tick;
        } else _exit(11);
    }
}
