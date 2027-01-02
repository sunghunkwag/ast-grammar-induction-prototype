#include "pool.h"
#include "box.h"
#include <math.h>
#include <string.h>
#include <unistd.h>

static Mind m;
static Pool p;
static Trace trace;
#define CHECK(x) do { if (!(x)) _exit(__LINE__); } while (0)

int main(void)
{
    if (box_enter()) _exit(1);
    Tick t;
    Frame f;
    CHECK(mind_init(&m,9,WIDTH) && mind_world(&m,2));
    unsigned q=mind_predict(&m,&t);
    CHECK(pool_valid(&p));
    features(&f,&trace,m.world+2,&t,q);
    for (int i=0;i<12;i++) record(&trace,&f,1);
    features(&f,&trace,m.world+2,&t,q);
    CHECK(f.bucket<8);
    Policy original=initial();
    Input in={&m,&t,&f};
    Skill hi={{15,15,15,15,15,15,15,15}};
    double delta=log2((double)steer(in,&hi)/steer(in,&original.skill));
    CHECK(delta>0);
    for (int i=0;i<WINDOW;i++) {
        preview(in);
        CHECK(!p.ready);
        credit(&p,f.bucket,1);
    }
    CHECK(p.ready && pool_valid(&p));
    CHECK(fabs(p.advantage[f.bucket][15]-WINDOW*delta)<1e-9);
    CHECK(p.preferred[f.bucket]>8);
    Policy live=calibrate(&p,original,LIVE), fixed=calibrate(&p,original,FIXED);
    CHECK(valid_policy(&live) && valid_policy(&fixed));
    CHECK(!memcmp(&live.skill,&fixed.skill,sizeof(Skill)));
    CHECK(!memcmp(&original.rule,&fixed.rule,sizeof(Rule)));
    CHECK(live.rule.bias[f.bucket]>0);
    for (unsigned i=0;i<GENES;i++) if (i!=f.bucket) {
        CHECK(p.preferred[i]==8 && live.rule.bias[i]==0);
        CHECK(live.skill.w[i]==8);
    }
    p.advantage[1][3]=NAN;
    CHECK(!pool_valid(&p));
    _exit(0);
}
