/* Each observation is disclosed once to 256 fully separate trajectories.
   No choice or scoring information ever comes back from the judge. */
#include "router.h"
#include "box.h"
#include <errno.h>
#include <string.h>
#include <unistd.h>

enum { SLOTS=8, MASKS=1<<SLOTS };
_Static_assert(WORLDS==1,"single active world per mask");
static Hired panel[MASKS];
static HiredTick ticks[MASKS];

static void birth(unsigned seed,unsigned visit)
{
    /* No donor-private state is copied into this visit. */
    Rule inherited=panel[0].live;
    uint8_t archive[SLOTS][8];
    memcpy(archive,panel[0].base.archive,sizeof archive);
    for (unsigned mask=0;mask<MASKS;++mask) {
        Hired *h=&panel[mask];
        if (!hired_init(h,seed,SLOTS)) _exit(10);
        if (visit) {
            h->live=inherited;
            h->base.publications=1;
            for (unsigned i=0;i<SLOTS;++i) {
                if (mask&(1u<<i)) {
                    /* Match the local tap initialization, before propose(). */
                    for (unsigned j=0;j<i;++j) h->base.archive[i][j]=j+1;
                } else memcpy(h->base.archive[i],archive[i],8);
            }
        }
        if (!mind_world(&h->base,0)) _exit(11);
    }
}

static void io(void *p,size_t n,int send)
{
    unsigned char *s=p;
    while (n) {
        ssize_t k=send ? write(1,s,n) : read(0,s,n);
        if (k<0 && errno==EINTR) continue;
        if (k<=0) _exit(2);
        s+=k;
        n-=k;
    }
}
#define READ(x) io(&(x),sizeof(x),0)
#define SEND(x) io(&(x),sizeof(x),1)

int main(void)
{
    if (box_enter()) _exit(1);
    uint32_t h[4],ack[2]={0x4d494e44u,sizeof panel[0]};
    READ(h);
    if (h[0]!=ack[0] || h[2]!=SLOTS || h[3]) _exit(3);
    SEND(ack);
    unsigned next=0, remaining=0;
    for (;;) {
        unsigned char cmd;
        READ(cmd);
        if (cmd=='Q') _exit(0);
        if (cmd=='W' && !remaining) {
            uint32_t w, price=8*(SLOTS*sizeof(Program)+sizeof(Rule));
            READ(w);
            if (w>=9 || w!=next++) _exit(4);
            birth(h[1],w);
            remaining=2048;
            SEND(price);
        } else if (cmd=='P' && remaining) {
            uint16_t q[MASKS+1];
            for (unsigned j=0;j<MASKS;++j) q[j]=hired_predict(&panel[j],&ticks[j]);
            q[MASKS]=ticks[0].legacy;
            SEND(q);
            READ(cmd);
            if (cmd!='0' && cmd!='1') _exit(5);
            uint32_t steps=0;
            for (unsigned j=0;j<MASKS;++j)
                steps+=hired_observe(&panel[j],&ticks[j],cmd-'0');
            SEND(steps);
            --remaining;
        } else _exit(6);
    }
}
