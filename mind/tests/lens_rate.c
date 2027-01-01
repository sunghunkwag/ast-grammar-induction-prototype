#include "route.h"
#include "box.h"
#include <unistd.h>

/* One uninterrupted lifetime on world zero, with no fork or replay. */
_Static_assert(WIDTH==8, "expected eight residents per path");
static Twin m;
static Output o;
static Policy policy[SELECTORS];
static Evidence evidence;
static Routing r;

int main(void)
{
    if (box_enter() || !twin_init(&m,97) || !twin_world(&m,0)) _exit(1);
    uint64_t result[3]={0};
    unsigned char x;
    ssize_t n;
    while ((n=read(0,&x,1))==1)
        for (int b=7;b>=0;b--) {
            forecast(&m,&o);
            route(&m,&o,&evidence,policy,&r);
            reward(&o,&evidence,policy,&r,(x>>b)&1,0,0);
            result[0]+=o.q[0]+r.q[0]+r.q[1]+r.q[2];
            result[1]+=disclose(&m,&o,(x>>b)&1);
        }
    result[2]=(uint64_t)m.a.base.world[0].changes+m.b.base.world[0].changes;
    if (n<0 || write(1,result,sizeof result)!=(ssize_t)sizeof result) _exit(2);
    _exit(0);
}
