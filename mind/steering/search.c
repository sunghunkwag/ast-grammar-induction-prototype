#include "steer.h"
#include <math.h>
#include <string.h>

Policy initial(void)
{
    return (Policy){{{8,8,8,8,8,8,8,8}},{{0},4,2,2,2}};
}

static int valid_rule(const Rule *r)
{
    for (unsigned k=0;k<GENES;k++)
        if (r->bias[k]<-6 || r->bias[k]>6) return 0;
    return r->radius>=1 && r->radius<=8 && r->breadth>=1 && r->breadth<=4 &&
           r->rewrite>=1 && r->rewrite<=4 && r->jump>=1 && r->jump<=4;
}

static int valid_skill(const Skill *p)
{
    for (unsigned k=0;k<GENES;k++) if (p->w[k]>15) return 0;
    return 1;
}

int valid_policy(const Policy *p)
{
    return valid_rule(&p->rule) && valid_skill(&p->skill);
}

int valid_search(const Search *s)
{
    if (!s->rng || s->phase>=WINDOW || !valid_policy(&s->parent) ||
        !valid_rule(&s->child)) return 0;
    for (unsigned i=0;i<TRIALS;i++) {
        const Book *b=&s->book[i];
        if (!valid_skill(&s->trial[i]) || b->rescued>HALF || b->broken>HALF ||
            !(b->gain>=0 && b->gain<=16*HALF && b->harm>=0 && b->harm<=16*HALF))
            return 0;
    }
    return 1;
}

static uint32_t random_word(uint32_t *state)
{
    uint32_t x=*state;
    x^=x<<13; x^=x>>17; x^=x<<5;
    return *state=x;
}

/* Reflect outward edits at a boundary so every chosen coordinate changes. */
static int move(int x, int by, int lo, int hi)
{
    if ((x==lo && by<0) || (x==hi && by>0)) by=-by;
    x+=by;
    return x<lo ? lo : (x>hi ? hi : x);
}

/* The rule writes a copy of itself. Two of the editable fields govern
   the number and size of edits to the NEXT rule. No executable bytes. */
static Rule rewrite(Rule r, uint32_t *rng)
{
    Rule next=r;
    unsigned first=random_word(rng)%12;
    for (unsigned j=0;j<4;j++) {
        unsigned x=random_word(rng), k=(first+5*j)%12;
        if (j>=r.rewrite) continue;
        int d=1+(x>>8)%r.jump;
        if (k<GENES) {
            if ((int)(x&15)>=8+r.bias[k]) d=-d;
            next.bias[k]=move(r.bias[k],d,-6,6);
        } else {
            if (x&1) d=-d;
            if (k==8) next.radius=move(r.radius,d,1,8);
            if (k==9) next.breadth=move(r.breadth,d,1,4);
            if (k==10) next.rewrite=move(r.rewrite,d,1,4);
            if (k==11) next.jump=move(r.jump,d,1,4);
        }
    }
    return next;
}

static Skill edit(Skill p, Rule r, uint32_t *rng)
{
    unsigned first=random_word(rng)%GENES;
    for (unsigned j=0;j<4;j++) {
        unsigned x=random_word(rng), k=(first+3*j)%GENES;
        if (j>=r.breadth) continue;
        int d=1+(x>>8)%r.radius;
        if ((int)(x&15)>=8+r.bias[k]) d=-d;
#ifdef POOLED
        /* A nonzero learned preference can aim for an absolute setting.
           Leave a quarter of draws for exploration, even near a boundary. */
        int gap=8+r.bias[k]-p.w[k];
        if (r.bias[k] && gap && ((x>>4)&3))
            d=gap>r.radius ? r.radius : (gap < -r.radius ? -r.radius : gap);
#endif
        p.w[k]=move(p.w[k],d,0,15);
    }
    return p;
}

void start_search(Search *s, Policy p, unsigned rng)
{
    memset(s,0,sizeof *s);
    s->parent=p;
    s->child=p.rule;
    s->rng=rng ? rng : 1;
}

void proposals_mode(Search *s, Predictions *out, Input in, unsigned mode)
{
    if (!s->phase) {
        s->child=rewrite(s->parent.rule,&s->rng);
        if (mode==FIXED) s->child=s->parent.rule;
        for (unsigned i=0;i<TRIALS;i++)
            s->trial[i]=edit(s->parent.skill,i<2 ? s->parent.rule : s->child,&s->rng);
    }
    out->q[0]=steer(in,&s->parent.skill);
    unsigned n=s->phase<HALF ? 4 : 2;
    for (unsigned i=0;i<n;i++) out->q[1+i]=steer(in,&s->trial[i]);
}

static double net(Book b) { return b.gain-b.harm; }

static void select_and_repair(Search *s, unsigned mode)
{
    /* Choose one descendant per rule. Contract a risky edit towards the
       parent once, then measure the repaired version from scratch. */
    for (unsigned j=0;j<2;j++) {
        unsigned i=2*j;
        if (net(s->book[i+1])>net(s->book[i])) i++;
        Skill p=s->trial[i];
        Book b=s->book[i];
        if (mode!=OPEN && b.broken>b.rescued) {
            for (unsigned k=0;k<GENES;k++)
                p.w[k]=(p.w[k]+s->parent.skill.w[k])/2;
            if (memcmp(&p,&s->trial[i],sizeof p)) s->audit.repairs++;
        }
        s->trial[j]=p;
    }
}

static void decide(Search *s, unsigned mode)
{
    int best=-1;
    double score=0;
    for (unsigned i=0;i<2;i++) {
        Book b=s->book[i];
        if (net(b)<=0 || !memcmp(&s->trial[i],&s->parent.skill,sizeof(Skill))) continue;
        if (mode!=OPEN && b.broken>b.rescued) {
            s->audit.rejected++;
            continue;
        }
        if (net(b)>score) { score=net(b); best=(int)i; }
    }
    s->audit.rounds++;
    if (best<0) return;
    s->parent.skill=s->trial[best];
    s->audit.edits++;
    s->audit.rescued+=s->book[best].rescued;
    s->audit.broken+=s->book[best].broken;
    if (best==1 && mode!=FIXED && net(s->book[1])>net(s->book[0]) &&
        memcmp(&s->child,&s->parent.rule,sizeof(Rule))) {
        s->parent.rule=s->child;
        s->audit.rewrites++;
    }
}

void learn(Search *s, const Predictions *out, unsigned bit, unsigned mode)
{
    unsigned base=out->q[0], n=s->phase<HALF ? 4 : 2;
    for (unsigned i=0;i<n;i++) {
        Book *b=&s->book[i];
        unsigned q=out->q[i+1];
        double delta=log2((double)(bit?q:65536-q)/(bit?base:65536-base));
        if (delta>=0) b->gain+=delta;
        else b->harm-=delta;
        int old=(base>=32768)==bit, now=(q>=32768)==bit;
        b->rescued+=!old && now;
        b->broken+=old && !now;
    }
    if (++s->phase==HALF) select_and_repair(s,mode);
    else if (s->phase==WINDOW) {
        decide(s,mode);
        s->phase=0;
    } else return;
    memset(s->book,0,sizeof s->book);
}
