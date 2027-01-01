#include "twin.h"
#include "box.h"
#include <errno.h>
#include <unistd.h>

void masks(const Twin *,const Output *,uint16_t[256]);
static Twin donor;
static Output tick;

static void io(void *p, size_t n, int send)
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
    uint32_t h[4], ack[2]={0x4d494e44u,sizeof donor};
    READ(h);
    if (h[0]!=ack[0] || h[2]!=WIDTH || h[3] || !twin_init(&donor,h[1])) _exit(3);
    SEND(ack);
    int started=0;
    for (;;) {
        unsigned char cmd;
        READ(cmd);
        if (cmd=='Q') _exit(0);
        if (cmd=='W') {
            uint32_t w, charge=3456;
            READ(w);
            if (w>=9 || !twin_world(&donor,w)) _exit(4);
            started=1;
            SEND(charge);
        } else if (cmd=='P' && started) {
            uint16_t q[256];
            forecast(&donor,&tick);
            masks(&donor,&tick,q);
            SEND(tick.q);
            SEND(q);
            READ(cmd);
            if (cmd!='0' && cmd!='1') _exit(5);
            uint32_t steps=disclose(&donor,&tick,cmd-'0');
            SEND(steps);
        } else if (cmd=='S') {
            SEND(donor);
        } else _exit(6);
    }
}
