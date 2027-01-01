/* A complete receiver per mask. Only the first address bank changes.
   No scored trajectory, private observation or selected mask is exported. */
#include "generate.h"
#include "box.h"
#include <errno.h>
#include <math.h>
#include <string.h>
#include <unistd.h>

enum { MASKS=128 };
_Static_assert(WORLDS==1,"single private world");
typedef struct {
    Code old, current;
    Rule hiring;
    float trust[4][12];
} Import;
_Static_assert(sizeof(Import)==768,"packed transfer");
typedef struct {
    Twin m;
    Generator gen;
    Output out;
    Moments block;
} Receiver;
typedef uint8_t Address[WIDTH][8];
static Receiver bank[MASKS];
static Import data;
static Address before, now;

static void start(unsigned seed)
{
    Library lib={0};
    for (unsigned k=0;k<LAGS;++k)
        if (!(data.old.v[k]>=0 && data.old.v[k]<=1 &&
              data.current.v[k]>=0 && data.current.v[k]<=1)) _exit(4);
    for (unsigned j=0;j<4;++j)
        for (unsigned k=0;k<12;++k) if (!(fabsf(data.trust[j][k])<=4.f)) _exit(4);
    for (unsigned k=0;k<16;++k) if (!(fabsf(data.hiring.row[k/4][k%4])<=2.f)) _exit(4);
    Generator scratch;
    lib.policy[POOL]=data.old;
    synthesize(&scratch,&lib,seed,POOL,&bank[0].m.a.base);
    memcpy(before,bank[0].m.a.base.archive,sizeof before);
    lib.policy[POOL]=data.current;
    for (unsigned mask=0;mask<MASKS;++mask) {
        Twin *m=&bank[mask].m;
        if (!twin_init(m,seed)) _exit(5);
        m->a.live=data.hiring;
        for (unsigned j=0;j<4;++j) memcpy(m->policy[j].w,data.trust[j],sizeof data.trust[j]);
        if (!twin_fork(m,0)) _exit(6);
        synthesize(&bank[mask].gen,&lib,seed,POOL,&m->a.base);
        if (!mask) memcpy(now,m->a.base.archive,sizeof now);
        for (unsigned i=1;i<WIDTH;++i)
            if ((mask>>(i-1))&1u) memcpy(m->a.base.archive[i],before[i],8);
        if (!twin_world(m,0)) _exit(7);
    }
}

static unsigned reveal(Receiver *r,unsigned bit)
{
    unsigned steps=disclose(&r->m,&r->out,bit);
    sample_moment(&r->block,bit,r->out.q[0]/65536.f);
    if (r->block.count==BLOCK) {
        Code codes[2];
        estimate(&r->block,codes);
        rewrite(&r->gen,codes,&r->m.a.base.world[0]);
        memset(&r->block,0,sizeof r->block);
    }
    return steps;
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
    uint32_t h[4],ack[2]={0x4d494e44u,sizeof data};
    READ(h);
    if (h[0]!=ack[0] || h[2]!=WIDTH || h[3]!=sizeof data) _exit(3);
    READ(data);
    SEND(ack);
    unsigned left=0,started=0;
    for (;;) {
        unsigned char cmd;
        READ(cmd);
        if (cmd=='Q') _exit(0);
        if (cmd=='W' && !started) {
            uint32_t w,price=5504;
            READ(w);
            if (w>=9) _exit(8);
            start(h[1]);
            started=1;
            left=1600;
            SEND(price);
            SEND(before);
            SEND(now);
        } else if (cmd=='P' && left) {
            uint16_t q[MASKS+PACKET-1];
            for (unsigned i=0;i<MASKS;++i) {
                forecast(&bank[i].m,&bank[i].out);
                q[i]=bank[i].out.q[0];
            }
            memcpy(q+MASKS,bank[0].out.q+1,(PACKET-1)*sizeof(uint16_t));
            SEND(q);
            READ(cmd);
            if (cmd!='0' && cmd!='1') _exit(9);
            uint32_t steps=0;
            for (unsigned i=0;i<MASKS;++i) steps+=reveal(&bank[i],cmd-'0');
            SEND(steps);
            --left;
        } else _exit(11);
    }
}
