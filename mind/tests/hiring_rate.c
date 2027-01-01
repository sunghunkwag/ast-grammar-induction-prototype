#include "router.h"
#include "box.h"
#include <unistd.h>

/* Same input, step accounting and diagnostic output as tests/rate.c. */
static Hired h;
static HiredTick t;
int main(void)
{
    if (box_enter() || !hired_init(&h,97,8) || !mind_world(&h.base,0)) _exit(1);
    uint64_t result[3]={0};
    unsigned char x;
    ssize_t n;
    while ((n=read(0,&x,1))==1)
        for (int b=7;b>=0;b--) {
            result[0]+=hired_predict(&h,&t);
            result[1]+=hired_observe(&h,&t,(x>>b)&1);
        }
    result[2]=h.base.world[0].changes;
    if (n<0 || write(1,result,sizeof result)!=(ssize_t)sizeof result) _exit(2);
    _exit(0);
}
