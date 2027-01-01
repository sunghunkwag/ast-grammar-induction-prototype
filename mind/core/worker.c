#include "mind.h"
#include "box.h"
#include <unistd.h>
#include <errno.h>

static Mind mind;
static Tick tick;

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

int main(void)
{
    if (box_enter()) _exit(1);
    uint32_t h[4], ready[2]={0x4d494e44u,sizeof mind};
    READ(h);
    if (h[0]!=ready[0]) _exit(3);
    if (h[3]) {
        if (h[3]!=sizeof mind) _exit(4);
        READ(mind);
        if (!mind_valid(&mind,h[1],h[2])) _exit(5);
    } else if (!mind_init(&mind,h[1],h[2])) _exit(6);
    SEND(ready);
    int pending=0;
    for (;;) {
        unsigned char command;
        READ(command);
        if (command=='Q') _exit(0);
        if (pending) {
            if (command!='0' && command!='1') _exit(7);
            uint32_t cost=mind_observe(&mind,&tick,command-'0');
            SEND(cost);
            pending=0;
        } else if (command=='C' && mind.current==WORLDS) {
            READ(mind.mode);
            if (mind.mode>2) _exit(8);
        } else if (command=='W') {
            uint32_t handle;
            READ(handle);
            if (!mind_world(&mind,handle)) _exit(9);
            uint32_t bits=8*sizeof(Program)*mind.width;
            SEND(bits);
        } else if (command=='P' && mind.current<WORLDS) {
            uint16_t p=mind_predict(&mind,&tick);
            SEND(p);
#ifdef ORACLE_TRACE
            for (unsigned i=0;i<mind.width;i++) SEND(tick.resident[i].p);
#endif
            pending=1;
        } else if (command=='S') {
            SEND(mind);
        } else _exit(10);
    }
}
