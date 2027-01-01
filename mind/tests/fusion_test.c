#include "box.h"
#include "generate.h"
#include <math.h>
#include <string.h>
#include <unistd.h>

#define MUST(test) do { if (!(test)) _exit(__LINE__); } while (0)

enum { SEED=53 };
static Library library;
static Mind m, copy;
static const Code zero;
static uint8_t archives[JOINT+1][WIDTH][8];

/* For binary X, the between-group sum of squares is proportional to r^2.
   The common variance cancels when scaling by the maximum over lags. */
static void check_scores(unsigned n, const unsigned bits[], const float predictions[],
                         const Code out[2])
{
    for (int k=0; k<2; ++k) {
        double score[LAGS], peak=0;
        for (int j=0; j<LAGS; ++j) {
            double total[2]={0}, count[2]={0};
            for (unsigned t=LAGS; t<n; ++t) {
                unsigned group=bits[t-j-1];
                count[group]++;
                total[group]+=(double)bits[t]-(k ? predictions[t] : 0);
            }
            double gap=count[0] && count[1] ? total[1]/count[1]-total[0]/count[0] : 0;
            score[j]=gap*gap*count[0]*count[1];
            if (score[j]>peak) peak=score[j];
        }
        for (int j=0; j<LAGS; ++j) {
            double expected=peak ? score[j]/peak : 0;
            MUST(fabs(out[k].v[j]-expected)<1e-6);
        }
    }
}

static void check_moments(void)
{
    unsigned bits[VISIT];
    float predictions[VISIT];
    for (int test=0; test<5; ++test) {
        unsigned n=test==2 ? VISIT : BLOCK;
        Moments mnt={0};
        Code out[2];
        for (unsigned t=0; t<n; ++t) {
            unsigned bit=((t+3)*(t+17)*563u>>7)&1;
            float p=.25f;
            if (test<2) bit=test;
            if (t>=LAGS) {
                if (test==2) {
                    bit=bits[t-13];
                    p=(float)bits[t-13];
                }
                if (test==3) {
                    bit=1;
                    p=(float)bits[t-19];
                }
                if (test==4) p=(3*bits[t-3]+bits[t-64])*.25f;
            }
            bits[t]=bit;
            predictions[t]=p;
            sample_moment(&mnt, bit, p);
            if (t==LAGS-1) {
                estimate(&mnt, out);
                MUST(!memcmp(&out[0], &zero, sizeof zero));
                MUST(!memcmp(&out[1], &zero, sizeof zero));
            }
        }
        MUST(mnt.count==n);
        estimate(&mnt, out);
        check_scores(n, bits, predictions, out);
        if (test==2) MUST(out[0].v[12]==1 && !memcmp(&out[1], &zero, sizeof zero));
        if (test==3) MUST(out[1].v[18]==1 && !memcmp(&out[0], &zero, sizeof zero));
    }
}

static void check_library(void)
{
    const Code a[2]={{{1,.25f,.5f,0}}, {{.5f,1,0}}};
    const Code b[2]={{{.5f,.75f,0,1}}, {{0,.5f,1}}};
    const Code c[2]={{{0,1,.25f,0}}, {{1,0,.25f}}};
    const Code d[2]={{{.25f,1,0,0}}, {{.75f,0,1}}};
    publish(&library, 11, a);
    publish(&library, 11, b);
    MUST(!memcmp(&library.policy[AGREE], &zero, sizeof zero));
    publish(&library, 2, c);
    publish(&library, 11, a);
    publish(&library, 37, d);
    MUST(library.visits[11]==3 && library.visits[2]==1 && library.visits[37]==1);
    MUST(!memcmp(&library.last, &d[0], sizeof zero));
    for (int k=0; k<2; ++k) {
        for (int j=0; j<LAGS; ++j) {
            double x=(2*a[k].v[j]+b[k].v[j])/3., y=c[k].v[j], z=d[k].v[j];
            MUST(fabs(library.mean[11][k].v[j]-x)<1e-7);
            int policy=k ? RESIDUAL : POOL;
            MUST(fabs(library.policy[policy].v[j]-(x+y+z)/3)<1e-7);
            if (!k) MUST(fabs(library.policy[AGREE].v[j]-sqrt((x*y+x*z+y*z)/3))<1e-7);
        }
    }
    MUST(library.policy[AGREE].v[3]==0);
}

static void check_taps(const uint8_t taps[7], unsigned slot)
{
    for (unsigned k=0; k<7; ++k) {
        if (k>=slot) MUST(taps[k]==0);
        else {
            MUST(taps[k]>=1 && taps[k]<=LAGS);
            for (unsigned j=0; j<k; ++j) MUST(taps[k]!=taps[j]);
        }
    }
}

static void check_rewrite(Generator g)
{
    MUST(mind_world(&m, 5));
    World *w=&m.world[5];
    for (unsigned i=0; i<WIDTH; ++i) {
        const Neuron *n=&w->neuron[i];
        if (g.arm!=JOINT)
            MUST(!memcmp(&n->pair[n->active].program, m.archive[i], 8));
    }
    for (unsigned t=0; t<BLOCK; ++t) {
        Tick tick;
        MUST(mind_predict(&m, &tick)>0);
        MUST(mind_observe(&m, &tick, ((t*79u)>>3)&1)==2*WIDTH);
    }
    MUST(w->ticks==BLOCK);
    const Code local[2]={{{[12]=1}}, {{[18]=1}}};
    const Code other[2]={{{[58]=1}}, {{[62]=1}}};
    World before=*w, alternate=*w;
    Generator alt=g;
    rewrite(&g, local, w);
    rewrite(&alt, other, &alternate);
    MUST(g.blocks==1 && g.rng==alt.rng);
    unsigned residual=g.arm==RESIDUAL || g.arm==RESIDUAL_FIXED;
    MUST(!memcmp(&g.local, &local[residual], sizeof zero));
    if (g.arm==JOINT) {
        MUST(!g.proposals && !g.changes && !memcmp(w, &before, sizeof before));
        return;
    }
    MUST(g.proposals==7 && g.changes==7);
    int fixed=(g.arm>=POOL_FIXED && g.arm<=RESIDUAL_FIXED) || g.arm==UNIFORM;
    MUST((memcmp(w, &alternate, sizeof alternate)==0)==fixed);
    MUST(!memcmp(&w->neuron[0], &before.neuron[0], sizeof(Neuron)));
    static const Vec empty[CELLS];
    for (unsigned i=1; i<WIDTH; ++i) {
        Neuron *n=&w->neuron[i];
        MUST(n->active==before.neuron[i].active);
        const Learner *live=&n->pair[n->active], *trial=&n->pair[1-n->active];
        MUST(!memcmp(live, &before.neuron[i].pair[n->active], sizeof *live));
        MUST(!memcmp(trial->memory, empty, sizeof empty) && trial->error==0.f);
        check_taps(trial->program.tap, i);
        unsigned changed=0;
        for (unsigned k=0; k<i; ++k) changed+=live->program.tap[k]!=trial->program.tap[k];
        MUST(changed==1);
    }
    const Code first=g.local;
    rewrite(&g, other, w);
    MUST(g.blocks==2 && g.proposals==14);
    for (unsigned j=0; j<LAGS; ++j)
        MUST(g.local.v[j]==.5f*(first.v[j]+other[residual].v[j]));
}

static void check_birth(unsigned arm)
{
    Generator g, again;
    MUST(mind_init(&m, SEED, WIDTH));
    copy=m;
    synthesize(&g, &library, SEED, arm, &m);
    MUST(g.arm==arm && !g.blocks && !g.proposals && !g.changes);
    MUST(!memcmp(&g.local, &zero, sizeof zero));
    MUST(!memcmp(m.world, copy.world, sizeof m.world));
    MUST(m.current==WORLDS && !m.mode && !m.lived && mind_valid(&m, SEED, WIDTH));
    if (arm==JOINT) MUST(!memcmp(&m, &copy, sizeof m));
    else {
        MUST(m.publications>0);
        for (unsigned i=0; i<WIDTH; ++i) {
            check_taps(m.archive[i], i);
            MUST(m.archive[i][7]==0);
        }
    }
    memcpy(archives[arm], m.archive, sizeof archives[arm]);
    if (arm<=RESIDUAL_FIXED) {
        MUST(!memcmp(&g.prior, &library.policy[arm%3], sizeof zero));
        if (arm>=POOL_FIXED) MUST(!memcmp(archives[arm], archives[arm%3], sizeof archives[arm]));
    }
    if (arm==RECENT) MUST(!memcmp(&g.prior, &library.last, sizeof zero));
    if (arm==UNIFORM || arm==PRIVATE) MUST(!memcmp(&g.prior, &zero, sizeof zero));
    if (arm==PRIVATE) MUST(!memcmp(archives[arm], archives[UNIFORM], sizeof archives[arm]));
    synthesize(&again, &library, SEED, arm, &copy);
    MUST(!memcmp(&g, &again, sizeof g) && !memcmp(&m, &copy, sizeof m));
    check_rewrite(g);
}

int main(void)
{
    MUST(box_enter()==0);
    check_moments();
    check_library();
    for (unsigned arm=POOL; arm<=JOINT; ++arm) check_birth(arm);
    _exit(0);
}
