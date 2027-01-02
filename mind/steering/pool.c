#include "pool.h"
#include <math.h>

static uint16_t forecast[16];

int pool_valid(const Pool *p)
{
    if (p->phase>=WINDOW || p->ready>1) return 0;
    for (unsigned i=0;i<GENES;i++) {
        if (p->preferred[i]>15 || p->advantage[i][8]!=0) return 0;
        for (unsigned j=0;j<16;j++)
            if (!isfinite(p->advantage[i][j])) return 0;
    }
    return 1;
}

void preview(Input in)
{
    Skill test={{0}};
    for (unsigned i=0;i<16;i++) {
        test.w[in.f->bucket]=i;
        forecast[i]=steer(in,&test);
    }
}

void credit(Pool *p, unsigned bucket, unsigned bit)
{
    double base=bit ? forecast[8] : 65536-forecast[8];
    for (unsigned i=0;i<16;i++) {
        double q=bit ? forecast[i] : 65536-forecast[i];
        p->advantage[bucket][i]+=log2(q/base);
    }
    if (++p->phase!=WINDOW) return;
    p->phase=0;
    p->ready=1;
    for (unsigned k=0;k<GENES;k++) {
        double best=0;
        p->preferred[k]=8;
        for (int i=0;i<16;i++) {
            double score=p->advantage[k][i]-(i-8)*(i-8)/32.;
            if (score>best) {
                p->preferred[k]=i;
                best=score;
            }
        }
    }
}

/* Pooling affects only a new birth. Never replace an existing resident.
   An ongoing publisher retains its own learned lineage, including changes
   to the rule's self-edit operators. Only the compact policy is exported. */
Policy calibrate(const Pool *p, Policy task, unsigned mode)
{
    if (!p->ready) return task;
    for (unsigned k=0;k<GENES;k++) {
        int a=p->preferred[k];
        task.skill.w[k]=(3*a+task.skill.w[k]+2)/4;
        if (mode!=FIXED) {
            int combined=3*(a-8)+task.rule.bias[k];
            int v=(combined+(combined<0 ? -2 : 2))/4;
            task.rule.bias[k]=v < -6 ? -6 : (v>6 ? 6 : v);
        }
    }
    return task;
}
