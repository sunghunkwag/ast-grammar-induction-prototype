#include "twin.h"
#include "box.h"
#include <errno.h>
#include <unistd.h>

static Twin m;
static Output o;
_Static_assert(sizeof(Twin)<16*1024*1024,"snapshot bound");
_Static_assert(sizeof(Policy)==96,"gate and optimizer tariff");
static void send_or_read(void *data,size_t size,int send)
{
    unsigned char *p=data;
    while (size) {
        ssize_t n=send ? write(1,p,size) : read(0,p,size);
        if (n<0 && errno==EINTR) continue;
        if (n<=0) _exit(2);
        size-=n;
        p+=n;
    }
}
#define READ(x) send_or_read(&(x),sizeof(x),0)
#define SEND(x) send_or_read(&(x),sizeof(x),1)

int main(void)
{
    if (box_enter()) _exit(1);
    uint32_t h[4],ack[2]={0x4d494e44u,sizeof m};
    READ(h);
    if (h[0]!=ack[0] || h[2]!=WIDTH) _exit(3);
    if (h[3]) {
        if (h[3]!=sizeof m) _exit(4);
        READ(m);
        if (!twin_valid(&m,h[1])) _exit(5);
    } else if (!twin_init(&m,h[1])) _exit(6);
    SEND(ack);
    int started=0, pending=0;
    for (;;) {
        unsigned char cmd;
        READ(cmd);
        if (cmd=='Q') _exit(0);
        if (pending) {
            if (cmd!='0' && cmd!='1') _exit(7);
            uint32_t steps=disclose(&m,&o,cmd-'0');
            if (!steps) _exit(8);
            SEND(steps);
            pending=0;
        } else if (cmd=='F' && !started) {
            uint32_t g;
            READ(g);
            if (!twin_fork(&m,g)) _exit(9);
        } else if (cmd=='J') {
            uint32_t ledger[2]={m.replay,m.fresh};
            SEND(ledger);
        } else if (cmd=='W') {
            uint32_t w;
            READ(w);
            if (!twin_world(&m,w)) _exit(10);
            started=1;
            uint32_t price=8*(2*(WIDTH*sizeof(Program)+sizeof(Rule))+sizeof m.policy[0].w);
            SEND(price);
        } else if (cmd=='P' && started) {
            forecast(&m,&o);
            SEND(o.q);
            pending=1;
        } else if (cmd=='S') {
            SEND(m);
        } else if (cmd=='G') {
            SEND(m.policy);
        } else _exit(11);
    }
}
