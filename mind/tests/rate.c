#include "mind.h"
#include "box.h"
#include <unistd.h>

/* Diagnostic only. There is no scoring channel or feedback to a deployed mind. */
static Mind m;
static Tick t;
int main(void)
{
    if (box_enter() || !mind_init(&m,97,8) || !mind_world(&m,0)) _exit(1);
    uint64_t result[3]={0};
    unsigned char x;
    ssize_t n;
    while ((n=read(0,&x,1))==1)
        for (int b=7;b>=0;b--) {
            result[0]+=mind_predict(&m,&t);
            result[1]+=mind_observe(&m,&t,(x>>b)&1);
        }
    result[2]=m.world[0].changes;
    if (n<0 || write(1,result,sizeof result)!=(ssize_t)sizeof result) _exit(2);
    _exit(0);
}
