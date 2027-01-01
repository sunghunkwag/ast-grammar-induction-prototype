#include "box.h"
#include "router.h"
#include <math.h>
#include <string.h>
#include <unistd.h>

#define MUST(test) do { if (!(test)) _exit(__LINE__); } while (0)

enum { WIDTH=8, SEED=41 };
static Hired parent, forked;
static Mind control;
static const Rule zero;

/* Independent scalar calculation in double precision. Perturb one entry of
   M before computing v^T M v / (1 + v^T v) directly from the core signals. */
static double reference(const Tick *tick, const Rule *m, int r, int c,
                        double delta, double *alpha)
{
    const World *w=&control.world[control.current];
    double total=0, vote=0;
    for (unsigned i=0; i<WIDTH; ++i) {
        const Signal *s=&tick->resident[i];
        double denom=1, quadratic=0;
        for (int j=0; j<4; ++j) {
            double v=s->voice[j];
            denom+=v*v;
            for (int k=0; k<4; ++k) {
                double a=m->row[j][k];
                if (j==r && k==c) a+=delta;
                quadratic+=v*a*s->voice[k];
            }
        }
        double weight=w->neuron[i].hire*exp(quadratic/denom);
        if (alpha) alpha[i]=weight;
        total+=weight;
        vote+=weight*s->p;
    }
    if (alpha)
        for (unsigned i=0; i<WIDTH; ++i) alpha[i]/=total;
    return vote/total;
}

static double likelihood(double p, unsigned bit)
{
    return bit ? log(p) : log1p(-p);
}

/* Fork just before a publication, so a changed base update or archive is visible. */
static int check_arm(unsigned arm, unsigned bit)
{
    forked=parent;
    control=parent.base;
    control.mode=(arm==RULE_ONLY || arm==COLD);
    MUST(hired_fork(&forked, arm));
    MUST(forked.arm==arm && hired_valid(&forked, SEED, WIDTH));
    MUST(!memcmp(&forked.base, &control, sizeof control));
    Rule before=(arm==LOCAL || arm==COLD) ? zero : parent.live;
    MUST(!memcmp(&forked.live, &before, sizeof before));

    Tick original={0};
    HiredTick tick={0};
    uint16_t legacy=mind_predict(&control, &original);
    uint16_t q=hired_predict(&forked, &tick);
    MUST(tick.legacy==legacy && tick.original.p==original.p);
    MUST(!memcmp(&forked.base, &control, sizeof control));
    MUST(!memcmp(&forked.live, &before, sizeof before));
    double alpha[WIDTH];
    double p=reference(&original, &before, -1, -1, 0, alpha);
    MUST(fabs(tick.mix-p)<1e-6);
    for (unsigned i=0; i<WIDTH; ++i)
        MUST(fabs(tick.weight[i]-alpha[i])<1e-6);
    uint16_t routed=(uint16_t)(65536.f*tick.mix+.5f);
    MUST(q==(arm==LEGACY ? legacy : routed));
    if (arm==LOCAL || arm==COLD) MUST(q==legacy);
    if (arm==LEGACY) MUST(legacy!=routed);

    MUST(hired_observe(&forked, &tick, bit)==2*WIDTH);
    if (arm==FROZEN) MUST(!memcmp(&forked.live, &before, sizeof before));
    int clipped=0, changed=0;
    const double eps=1e-5;
    for (int j=0; j<4; ++j) {
        for (int k=0; k<4; ++k) {
            double plus=reference(&original, &before, j, k, eps, NULL);
            double minus=reference(&original, &before, j, k, -eps, NULL);
            double slope=(likelihood(plus, bit)-likelihood(minus, bit))/(2*eps);
            double target=before.row[j][k]+slope/16;
            clipped+=(target>2 || target< -2);
            target=fmin(2, fmax(-2, target));
            changed+=fabs(target-before.row[j][k])>1e-5;
            if (arm!=FROZEN) MUST(fabs(forked.live.row[j][k]-target)<2e-6);
        }
    }
    MUST(changed>0);
    MUST(mind_observe(&control, &original, bit)==2*WIDTH);
    MUST(!memcmp(&forked.base, &control, sizeof control));
    MUST(hired_valid(&forked, SEED, WIDTH));
    return clipped;
}

static void check_validation(void)
{
    MUST(!hired_valid(&parent, SEED+1, WIDTH));
    MUST(!hired_valid(&parent, SEED, WIDTH-1));
    forked=parent;
    MUST(!hired_fork(&forked, COLD+1));
    MUST(!memcmp(&parent, &forked, sizeof parent));
    forked.magic^=1;
    MUST(!hired_valid(&forked, SEED, WIDTH));
    forked=parent;
    forked.arm=COLD+1;
    MUST(!hired_valid(&forked, SEED, WIDTH));
    forked=parent;
    forked.base.mode=1;
    MUST(!hired_valid(&forked, SEED, WIDTH));
    forked=parent;
    forked.base.world[0].neuron[0].active=2;
    MUST(!hired_valid(&forked, SEED, WIDTH));
    float bad[]={NAN, INFINITY, -INFINITY, 2.001f, -2.001f};
    forked=parent;
    for (unsigned i=0; i<sizeof bad/sizeof bad[0]; ++i) {
        forked.live.row[3][2]=bad[i];
        MUST(!hired_valid(&forked, SEED, WIDTH));
    }
}

int main(void)
{
    MUST(box_enter()==0);
    unsigned char bytes[512];
    for (size_t n=0; n<sizeof bytes;) {
        ssize_t count=read(0, bytes+n, sizeof bytes-n);
        MUST(count>0);
        n+=(size_t)count;
    }
    MUST(!hired_init(&parent, SEED, 0));
    MUST(!hired_init(&parent, SEED, MAX_WIDTH+1));
    MUST(hired_init(&parent, SEED, WIDTH));
    MUST(parent.arm==FULL && !memcmp(&parent.live, &zero, sizeof zero));
    MUST(hired_valid(&parent, SEED, WIDTH));
    MUST(mind_world(&parent.base, 0));
    MUST(mind_init(&control, SEED, WIDTH) && mind_world(&control, 0));
    for (unsigned n=0; n<8*sizeof bytes-1; ++n) {
        Tick original;
        HiredTick tick;
        MUST(hired_predict(&parent, &tick)>0);
        MUST(mind_predict(&control, &original)==tick.legacy);
        unsigned bit=(bytes[n/8]>>(7-n%8))&1u;
        MUST(hired_observe(&parent, &tick, bit)==2*WIDTH);
        MUST(mind_observe(&control, &original, bit)==2*WIDTH);
    }
    MUST(!memcmp(&parent.base, &control, sizeof control));
    MUST(parent.base.publications==15);
    MUST(memcmp(&parent.live, &zero, sizeof zero));
    check_validation();
    unsigned last=bytes[511]&1u;
    for (unsigned arm=FULL; arm<=COLD; ++arm) check_arm(arm, last);

    /* At the same boundary, test both possible reveals with saturated entries. */
    parent.live.row[0][0]=2.f;
    parent.live.row[1][1]=-2.f;
    parent.live.row[3][3]=-0.f;
    int clipped=check_arm(FULL, 0);
    clipped+=check_arm(FULL, 1);
    MUST(clipped>0);
    check_arm(FROZEN, last);
    _exit(0);
}
