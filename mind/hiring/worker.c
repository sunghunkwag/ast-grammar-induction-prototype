#include "router.h"
#include "box.h"
#include <errno.h>
#include <unistd.h>

/* Replay retains only bits already disclosed to a cold, single-world learner. */
typedef struct {
    Hired h;
    uint32_t replay_generation, fresh, repeated, ready;
    unsigned char past[200];
} State;

static State state;
static HiredTick tick;
_Static_assert(sizeof(Rule)==64, "scoring rule tariff");

static void transfer(void *buffer, size_t size, int writing)
{
    unsigned char *p=buffer;
    while (size) {
        ssize_t n=writing ? write(1,p,size) : read(0,p,size);
        if (n<0 && errno==EINTR) continue;
        if (n<=0) _exit(2);
        p+=n; size-=(size_t)n;
    }
}
#define READ(x) transfer(&(x),sizeof(x),0)
#define SEND(x) transfer(&(x),sizeof(x),1)

static uint32_t reveal(unsigned bit)
{
    Hired *h=&state.h;
    uint32_t steps=hired_observe(h,&tick,bit);
    if (!state.replay_generation) return steps;
    unsigned k=state.fresh;
    if (k>=1600) _exit(12);
    state.past[k/8]|=bit<<(7-(k%8));
    unsigned n=++state.fresh;
    if (n%64==0 && n<1600) {
        unsigned count=768*state.replay_generation;
        for (unsigned i=0; i<count; ++i) {
            unsigned j=(i+n-count%n)%n;
            hired_predict(h,&tick);
            steps+=hired_observe(h,&tick,(state.past[j/8]>>(7-j%8))&1u);
        }
        state.repeated+=count;
    }
    return steps;
}

int main(void)
{
    if (box_enter()) _exit(1);
    uint32_t request[4], ack[2]={0x4d494e44u,sizeof state};
    Hired *h=&state.h;
    READ(request);
    if (request[0]!=ack[0]) _exit(3);
    if (request[3]) {
        if (request[3]!=sizeof state) _exit(4);
        READ(state);
        if (!hired_valid(h,request[1],request[2]) || state.ready>2 ||
            state.replay_generation>4 || state.fresh>1600 ||
            (state.replay_generation && h->arm!=COLD)) _exit(5);
    } else if (!hired_init(h,request[1],request[2])) _exit(6);
    SEND(ack);
    int pending=0, started=0, configured=0;
    for (;;) {
        unsigned char cmd;
        READ(cmd);
        if (cmd=='Q') _exit(0);
        if (pending) {
            if (cmd!='0' && cmd!='1') _exit(7);
            uint32_t steps=reveal(cmd-'0');
            SEND(steps);
            pending=0;
        } else if (cmd=='F' && !started && !configured && !state.ready) {
            uint32_t params[2];
            READ(params);
            if (!hired_fork(h,params[0]) || params[1]>4 ||
                (params[1] && (h->arm!=COLD || h->base.lived))) _exit(8);
            state.replay_generation=params[1];
            state.ready=configured=1;
        } else if (cmd=='W') {
            uint32_t handle;
            READ(handle);
            if (handle>=WORLDS || (state.ready==1 && h->base.world[handle].rng) ||
                (state.ready==2 && h->base.current!=handle)) _exit(9);
            if (state.ready) state.ready=2;
            if (!mind_world(&h->base,handle)) _exit(10);
            started=1;
            uint32_t bits=8*(sizeof(Program)*h->base.width+sizeof(Rule));
            SEND(bits);
        } else if (cmd=='P' && started) {
            uint16_t pair[2];
            pair[0]=hired_predict(h,&tick);
            pair[1]=tick.legacy;
            SEND(pair);
            pending=1;
        } else if (cmd=='S') {
            SEND(state);
        } else if (cmd=='J') {
            uint32_t counts[2]={state.replay_generation,state.fresh};
            SEND(counts);
        } else if (cmd=='M') {
            SEND(h->live);
        } else _exit(11);
    }
}
