#include "box.h"
#include "gate.h"
#include <math.h>
#include <string.h>
#include <unistd.h>

#define MUST(test) do { if (!(test)) _exit(__LINE__); } while (0)

static Features fixture(void)
{
    HiredTick a={0}, b={0};
    a.mix=.75f+.25f/65536;
    b.mix=.25f-.25f/65536;
    for (unsigned i=0; i<8; ++i) {
        /* Two symmetric populations with variances 1/64 and 1/256. */
        a.original.resident[i].p=i<4 ? .625f : .875f;
        b.original.resident[i].p=i<4 ? .1875f : .3125f;
    }
    History h={{-1.f/64, 2.f/64, -3.f/64}, {3.f/64, 3.f/64, 3.f/64}};
    Features f;
    features(&f, &h, &a, &b);
    MUST(f.a==.75f && f.b==.25f);
    const float expected[12]={1, -.25f, .5f, -.75f, -.5f, .5f,
                              .125f, -.25f, .375f, -.125f, .25f, -.375f};
    for (int i=0; i<12; ++i) MUST(f.x[i]==expected[i]);
    return f;
}

static void check_history(const Features *f)
{
    History h={0};
    const double rates[]={.25, 1./32, 1./256};
    const unsigned bits[]={0, 1, 0, 0, 1};
    const double errors[]={-.5, .5, -.5, -.5, .5};
    for (int n=0; n<5; ++n) {
        advance(&h, f, bits[n]);
        for (int i=0; i<3; ++i) {
            /* Sum the entire geometric kernel independently of the recurrence. */
            double delta=0, scale=0;
            for (int k=0; k<=n; ++k) {
                double weight=rates[i]*pow(1-rates[i], n-k);
                delta+=weight*errors[k];
                scale+=weight*fabs(errors[k]);
            }
            MUST(fabs(h.delta[i]-delta)<5e-8);
            MUST(fabs(h.scale[i]-scale)<5e-8);
        }
    }
}

static int enabled(unsigned mask, int j)
{
    return j==0 || mask==3 || (mask==1 && j<=3) || (mask==2 && (j==4 || j==5));
}

/* Direct log likelihood of a mixture, perturbing one coefficient in double
   precision. The numerical derivative never uses the gate's own predictions. */
static double likelihood(const Policy *p, const Features *f, unsigned mask,
                         unsigned bit, int j, double change)
{
    double z=0;
    for (int i=0; i<12; ++i)
        if (enabled(mask, i)) z+=(p->w[i]+(i==j ? change : 0))*f->x[i];
    double odds=exp(z);
    double q=(odds*f->a+f->b)/(1+odds);
    return bit ? log(q) : log1p(-q);
}

static void check_update(const Features *f, unsigned mask, unsigned bit)
{
    Policy p;
    for (int i=0; i<12; ++i) {
        p.w[i]=(float)(i-4)/16;
        p.g2[i]=(float)i/16;
    }
    p.w[0]=-0.f;
    p.g2[0]=-0.f;
    Policy before=p;
    Decision d=decide(&p, f, mask);
    MUST(!memcmp(&p, &before, sizeof p));
    double expected=exp(likelihood(&before, f, mask, 1, -1, 0));
    MUST(fabs(d.mix-expected)<2e-7);
    MUST(fabs(d.trust-(expected-f->b)/(f->a-f->b))<2e-7);
    MUST(d.mix>=fmin(f->a, f->b) && d.mix<=fmax(f->a, f->b));
    adapt(&p, f, d, bit, mask, 1);
    MUST(!memcmp(&p, &before, sizeof p));
    adapt(&p, f, d, bit, mask, 0);
    const double eps=1e-5;
    for (int i=0; i<12; ++i) {
        double plus=likelihood(&before, f, mask, bit, i, eps);
        double minus=likelihood(&before, f, mask, bit, i, -eps);
        double grad=(plus-minus)/(2*eps);
        double g2=before.g2[i]+grad*grad;
        double w=before.w[i]+.25*grad/sqrt(1+g2);
        MUST(fabs(p.g2[i]-g2)<2e-7);
        MUST(fabs(p.w[i]-w)<2e-7);
        if (enabled(mask, i)) {
            MUST(p.g2[i]>before.g2[i] && p.w[i]!=before.w[i]);
        } else {
            MUST(p.g2[i]==before.g2[i] && p.w[i]==before.w[i]);
        }
    }
}

static void check_limits(Features f)
{
    Policy zero={0};
    Decision start=decide(&zero, &f, 3);
    MUST(start.trust==.5f && start.mix==.5f);
    MUST(quantize(0)==1 && quantize(1)==65535 && quantize(1.5f/65536)==2);
    for (int sign=-1; sign<=1; sign+=2) {
        Policy p={0};
        p.w[0]=4.f*sign;
        Decision d=decide(&p, &f, 0);
        adapt(&p, &f, d, sign>0, 0, 0);
        MUST(p.w[0]==4.f*sign && p.g2[0]>0);
        for (int i=1; i<12; ++i)
            p.w[i]=copysignf(4.f, f.x[i]*sign);
        d=decide(&p, &f, 3);
        MUST(fabs(d.trust-1/(1+exp(-12.*sign)))<1e-7);
        MUST(d.mix>f.b && d.mix<f.a);
    }
    f.a=f.b;
    Policy equal=zero;
    Decision d=decide(&equal, &f, 3);
    MUST(d.mix==f.b);
    adapt(&equal, &f, d, 1, 3, 0);
    MUST(!memcmp(&equal, &zero, sizeof equal));
}

int main(void)
{
    MUST(box_enter()==0);
    Features f=fixture();
    check_history(&f);
    check_limits(f);
    for (unsigned mask=0; mask<4; ++mask)
        for (unsigned bit=0; bit<2; ++bit) check_update(&f, mask, bit);
    _exit(0);
}
