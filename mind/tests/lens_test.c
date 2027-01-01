#include "box.h"
#include "route.h"
#include <math.h>
#include <string.h>
#include <unistd.h>

#define MUST(test) do { if (!(test)) _exit(__LINE__); } while (0)

static Twin twin;
static Output out;
static Evidence prior;
static Policy initial[SELECTORS];
static double x[WIDTH][METHODS][12], za[WIDTH], zb[WIDTH];

/* Set distinct private cells after a common synthetic prefix. Tap 2 reads
   the penultimate bit of the prefix, which is one. */
static void fixture(void)
{
    MUST(twin_init(&twin, 67) && twin_world(&twin, 3));
    for (int k=7; k>=0; --k) {
        forecast(&twin, &out);
        MUST(disclose(&twin, &out, (0xb6u>>k)&1)==32);
    }
    for (int i=0; i<WIDTH; ++i) {
        for (int b=0; b<2; ++b) {
            World *w=&(b ? &twin.b : &twin.a)->base.world[3];
            Neuron *n=&w->neuron[i];
            n->active=i%2;
            n->hire=(i+1)*.125f;
            Learner *l=&n->pair[n->active];
            int address=b ? CELLS-1-i : 2*i+1;
            l->program.ear=l->program.gate=0;
            for (int k=0; k<7; ++k) l->program.tap[k]=(address>>k)&1 ? 2 : 0;
            l->memory[address]=b ? (Vec){-.25f, .125f, -.1875f, -.03125f*i}
                                 : (Vec){.375f, -.0625f, .03125f*i, .25f};
            if (!b) l->decoder=(Vec){.625f, .25f, .5f, .75f};
        }
        prior.fast[i]=(i+1)/32.f;
        prior.slow[i]=-(i+2)/64.f;
        for (int k=0; k<CELLS; ++k) {
            prior.a[i][k]=(k+i+1)/256.f;
            prior.b[i][k]=-(k+i+1)/256.f;
        }
    }
    forecast(&twin, &out);
    for (int j=0; j<SELECTORS; ++j)
        for (int k=0; k<12; ++k) {
            initial[j].w[k]=(j-k)/32.f;
            initial[j].g2[k]=(k+j)/16.f;
        }
    initial[6].w[0]=-0.f;
}

static double decode(double z)
{
    return .5+.5*z/(1+fabs(z));
}

/* Construct the three maps independently in scalar arithmetic. */
static void check_features(const Routing *r)
{
    for (int i=0; i<WIDTH; ++i) {
        unsigned ka=out.a.original.resident[i].address;
        unsigned kb=out.b.original.resident[i].address;
        MUST(ka==(unsigned)(2*i+1) && kb==(unsigned)(CELLS-1-i));
        Vec d=twin.a.base.world[3].neuron[i].pair[i%2].decoder;
        double u[4]={1,0,0,0};
        for (int k=0; k<4; ++k) {
            double a=out.a.x[i][k], b=out.b.x[i][k];
            u[1]+=a*a;
            u[2]+=b*b;
            u[3]+=a*b;
            x[i][0][4+k]=a*a-b*b;
            x[i][0][8+k]=a-b;
            za[i]+=d[k]*(double)out.a.original.resident[i].voice[k];
            zb[i]+=d[k]*(double)out.b.original.resident[i].voice[k];
        }
        for (int k=0; k<4; ++k) {
            for (int m=0; m<METHODS; ++m) x[i][m][k]=u[k];
            x[i][1][4+k]=u[k]*prior.fast[i];
            x[i][1][8+k]=u[k]*prior.slow[i];
            x[i][2][4+k]=u[k]*prior.a[i][ka];
            x[i][2][8+k]=u[k]*prior.b[i][kb];
        }
        for (int m=0; m<METHODS; ++m)
            for (int k=0; k<12; ++k) MUST(fabs(r->x[i][m][k]-x[i][m][k])<1e-7);
        MUST(r->z[i]==zb[i] && r->gap[i]==za[i]-zb[i]);
        MUST(r->weight[i]==out.a.weight[i]);
    }
}

static double probability(int j, int coordinate, double change)
{
    double sum=0;
    for (int i=0; i<WIDTH; ++i) {
        double logit=0;
        if (j<SELECTORS)
            for (int k=0; k<12; ++k)
                logit+=(initial[j].w[k]+(k==coordinate ? change : 0))*x[i][j%METHODS][k];
        double t=1/(1+exp(-logit));
        sum+=out.a.weight[i]*decode(t*za[i]+(1-t)*zb[i]);
    }
    return sum;
}

static void check_readouts(const Routing *r)
{
    Policy zero[SELECTORS]={0};
    Routing half={0}, changed={0};
    route(&twin, &out, &prior, zero, &half);
    for (int j=0; j<OUTPUTS; ++j) {
        double p=probability(j, -1, 0);
        MUST(r->q[j]==(uint16_t)(p*65536+.5));
        MUST(half.q[j]==r->q[SELECTORS]);
        if (j<SELECTORS) {
            MUST(fabs(r->p[j]-p)<2e-7);
            for (int i=0; i<WIDTH; ++i) MUST(half.t[j][i]==.5f);
        }
    }
    /* Remove every decoded forecast and trust decision, keeping only the
       permitted voices, addresses, normalized coordinates and A weights. */
    Output hidden={0};
    for (int i=0; i<WIDTH; ++i) {
        hidden.a.original.resident[i].voice=out.a.original.resident[i].voice;
        hidden.b.original.resident[i].voice=out.b.original.resident[i].voice;
        hidden.a.original.resident[i].address=out.a.original.resident[i].address;
        hidden.b.original.resident[i].address=out.b.original.resident[i].address;
        hidden.a.x[i]=out.a.x[i];
        hidden.b.x[i]=out.b.x[i];
        hidden.a.weight[i]=out.a.weight[i];
    }
    route(&twin, &hidden, &prior, initial, &changed);
    MUST(!memcmp(&changed, r, sizeof changed));
}

static void check_evidence(const Evidence *h, unsigned bit)
{
    for (int i=0; i<WIDTH; ++i) {
        double a=decode(za[i])-bit, b=decode(zb[i])-bit;
        double e=b*b-a*a;
        MUST(fabs(h->fast[i]-(7*prior.fast[i]+e)/8)<1e-7);
        MUST(fabs(h->slow[i]-(127*prior.slow[i]+e)/128)<1e-7);
        for (unsigned k=0; k<CELLS; ++k) {
            if (k==out.a.original.resident[i].address)
                MUST(fabs(h->a[i][k]-(3*prior.a[i][k]+e)/4)<1e-7);
            else MUST(h->a[i][k]==prior.a[i][k]);
            if (k==out.b.original.resident[i].address)
                MUST(fabs(h->b[i][k]-(3*prior.b[i][k]+e)/4)<1e-7);
            else MUST(h->b[i][k]==prior.b[i][k]);
        }
    }
}

static void check_reward(const Routing *r, unsigned bit, int branch)
{
    Policy p[SELECTORS];
    memcpy(p, initial, sizeof p);
    Evidence h=prior;
    reward(&out, &h, p, r, bit, branch, 1);
    MUST(!memcmp(&h, &prior, sizeof h) && !memcmp(p, initial, sizeof p));
    reward(&out, &h, p, r, bit, branch, 0);
    check_evidence(&h, bit);
    const double eps=1e-5;
    for (int j=0; j<SELECTORS; ++j) {
        if (branch && j>=2*METHODS) {
            MUST(!memcmp(&p[j], &initial[j], sizeof p[j]));
            continue;
        }
        MUST(p[j].g2[0]>initial[j].g2[0]);
        for (int k=0; k<12; ++k) {
            double plus=probability(j, k, eps), minus=probability(j, k, -eps);
            double grad=(bit ? log(plus)-log(minus) : log1p(-plus)-log1p(-minus))/(2*eps);
            double g2=initial[j].g2[k]+grad*grad;
            double w=initial[j].w[k]+.25*grad/sqrt(1+g2);
            MUST(fabs(p[j].g2[k]-g2)<2e-7);
            MUST(fabs(p[j].w[k]-w)<2e-7);
        }
    }
}

int main(void)
{
    MUST(box_enter()==0);
    fixture();
    Routing r={0};
    Evidence before=prior;
    Policy saved[SELECTORS];
    memcpy(saved, initial, sizeof saved);
    route(&twin, &out, &prior, initial, &r);
    check_features(&r);
    check_readouts(&r);
    MUST(!memcmp(&prior, &before, sizeof prior) && !memcmp(saved, initial, sizeof saved));
    for (unsigned bit=0; bit<2; ++bit) {
        check_reward(&r, bit, 0);
        check_reward(&r, bit, 2);
    }
    _exit(0);
}
