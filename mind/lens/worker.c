#include "route.h"
#include "box.h"
#include <errno.h>
#include <unistd.h>

/* Use the frozen, file-local learn() on each replay tick so the extra
   selector work happens inside the two original replay schedules. */
#include "../trust/twin.c"

typedef struct {
    Twin twin;
    Policy policy[SELECTORS];
    Evidence evidence[WORLDS];
} State;
static State state;
static Routing r;
static Output o;
_Static_assert(sizeof(State)<16*1024*1024,"snapshot bound");
_Static_assert(sizeof(Policy)==96,"12 float32 coefficients plus optimizer");

static int valid(unsigned seed)
{
    if (!twin_valid(&state.twin,seed)) return 0;
    for (unsigned j=0;j<SELECTORS;++j)
        for (unsigned k=0;k<12;++k)
            if (!(fabsf(state.policy[j].w[k])<=4.f && state.policy[j].g2[k]>=0.f
                  && isfinite(state.policy[j].g2[k]))) return 0;
    for (unsigned w=0;w<WORLDS;++w) {
        const Evidence *h=&state.evidence[w];
        for (unsigned i=0;i<WIDTH;++i) {
            if (!(fabsf(h->fast[i])<=1 && fabsf(h->slow[i])<=1)) return 0;
            for (unsigned c=0;c<CELLS;++c)
                if (!(fabsf(h->a[i][c])<=1 && fabsf(h->b[i][c])<=1)) return 0;
        }
    }
    return 1;
}

static void predict(Twin *m,Evidence *h)
{
    forecast(m,&o);
    route(m,&o,h,state.policy,&r);
}

static unsigned observe(Twin *m,Evidence *h,unsigned bit)
{
    if (m->replay && m->fresh>=1600) _exit(8);
    reward(&o,h,state.policy,&r,bit,m->branch,0);
    unsigned steps=learn(m,&o,bit,bit,0);
    if (!m->replay) return steps;
    unsigned k=m->fresh++;
    m->past[k/8]|=bit<<(7-k%8);
    unsigned n=m->fresh;
    if (n%64==0 && n<1600) {
        unsigned count=768*m->replay;
        for (unsigned i=0;i<count;++i) {
            unsigned j=(i+n-count%n)%n;
            unsigned l=n-64+i%64;
            unsigned a=(m->past[j/8]>>(7-j%8))&1u;
            unsigned b=(m->past[l/8]>>(7-l%8))&1u;
            predict(m,h);
            reward(&o,h,state.policy,&r,a,m->branch,1);
            steps+=learn(m,&o,a,b,1);
        }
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
    Twin *m=&state.twin;
    uint32_t h[4],ack[2]={0x4d494e44u,sizeof state};
    READ(h);
    if (h[0]!=ack[0] || h[2]!=WIDTH) _exit(3);
    if (h[3]) {
        if (h[3]!=sizeof state) _exit(4);
        READ(state);
        if (!valid(h[1])) _exit(5);
    } else if (!twin_init(m,h[1])) _exit(6);
    SEND(ack);
    Evidence *history=NULL;
    for (;;) {
        unsigned char cmd;
        READ(cmd);
        if (cmd=='Q') _exit(0);
        if (cmd=='F' && !history) {
            uint32_t g;
            READ(g);
            if (!twin_fork(m,g)) _exit(9);
            for (unsigned j=0;j<METHODS;++j) {
                memset(state.policy[j].g2,0,sizeof state.policy[j].g2);
                memset(&state.policy[j+METHODS],0,sizeof(Policy));
                state.policy[j+2*METHODS]=state.policy[j];
            }
        } else if (cmd=='J') {
            uint32_t counters[2]={m->replay,m->fresh};
            SEND(counters);
        } else if (cmd=='W') {
            uint32_t world;
            READ(world);
            if (!twin_world(m,world)) _exit(10);
            history=&state.evidence[world];
            uint32_t price=8*(2*(WIDTH*sizeof(Program)+sizeof(Rule))+sizeof state.policy[0].w);
            SEND(price);
        } else if (cmd=='P' && history) {
            predict(m,history);
            uint16_t packet[PACKET+OUTPUTS];
            memcpy(packet,o.q,sizeof o.q);
            memcpy(packet+PACKET,r.q,sizeof r.q);
            SEND(packet);
            READ(cmd);
            if (cmd!='0' && cmd!='1') _exit(7);
            unsigned steps=observe(m,history,cmd-'0');
            SEND(steps);
        } else if (cmd=='S') {
            SEND(state);
        } else if (cmd=='G') {
            SEND(state.policy);
        } else _exit(11);
    }
}
