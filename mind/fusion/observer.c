/* Diagnostic only. Each bank starts with the same original parent's rule.
   The only information from other homes used by the diagnostic is relative
   lag utility, computed after those observations have been disclosed. */
#include "router.h"
#include "box.h"
#include <errno.h>
#include <string.h>
#include <unistd.h>

enum { SLOTS=8, N=32, GROUPS=4, BANKS=1+N*GROUPS, LAGS=64, BITS=2048 };
_Static_assert(WORLDS==1,"one private world per trajectory");
typedef unsigned char Address[SLOTS][8];
static Address bank[BANKS];
static Hired panel[BANKS];
static HiredTick ticks[BANKS];
static double sum[LAGS], recent[LAGS];
static unsigned char priv[BITS];

static void record(void)
{
    double peak=0;
    for (int i=0;i<LAGS;++i) {
        double x=0,y=0,xy=0,n=BITS-LAGS;
        for (int j=LAGS;j<BITS;++j) {
            unsigned a=priv[j-1-i], b=priv[j];
            x+=a;
            y+=b;
            xy+=a*b;
        }
        double den=x*(n-x)*y*(n-y), num=n*xy-x*y;
        recent[i]=den ? num*num/den : 0;
        if (recent[i]>peak) peak=recent[i];
    }
    for (int i=0;i<LAGS;++i) {
        if (peak>0) recent[i]/=peak;
        sum[i]+=recent[i];
    }
    memset(priv,0,sizeof priv);
}

static uint32_t draw(uint32_t *s)
{
    uint32_t x=*s;
    x^=x<<13;
    x^=x>>17;
    x^=x<<5;
    return *s=x;
}

static void sample(Address out, const double mass[LAGS], uint32_t *rng)
{
    memset(out,0,sizeof(Address));
    for (unsigned i=1;i<SLOTS;++i) {
        double left[LAGS];
        memcpy(left,mass,sizeof left);
        for (unsigned k=0;k<i;++k) {
            double total=0;
            for (unsigned j=0;j<LAGS;++j) total+=left[j];
            double r=(draw(rng)+.5)*0x1p-32*total;
            unsigned pos=0;
            while (pos<LAGS && r>=left[pos]) r-=left[pos++];
            if (pos>=LAGS) _exit(13);
            out[i][k]=pos+1;
            left[pos]=0.;
        }
    }
}

static void generate(unsigned seed,unsigned visit)
{
    double mass[GROUPS][LAGS];
    uint32_t base=(seed*2654435761u+visit*2246822519u)|1u;
    uint32_t perm=base^0x41524600u;
    for (unsigned k=0;k<LAGS;++k) {
        double v=sum[k]/visit;
        mass[0][k]=mass[2][k]=.002+v*v;
        mass[1][k]=.002+recent[k]*recent[k];
        mass[3][k]=1.;
    }
    for (unsigned k=LAGS-1;k>0;--k) {
        unsigned j=draw(&perm)%(k+1);
        double t=mass[2][k];
        mass[2][k]=mass[2][j];
        mass[2][j]=t;
    }
    for (unsigned g=0;g<GROUPS;++g) {
        uint32_t rng=base;
        for (unsigned i=1+N*g;i<=N*(g+1);++i) {
            unsigned retry=0;
            for (;;) {
                if (++retry>128) _exit(14);
                sample(bank[i],mass[g],&rng);
                int novel=memcmp(bank[0],bank[i],sizeof(Address))!=0;
                for (unsigned j=1+N*g;j<i;++j)
                    if (!memcmp(bank[i],bank[j],sizeof(Address))) novel=0;
                if (novel) break;
            }
        }
    }
}

static void birth(unsigned seed,unsigned visit)
{
    Rule inherited=panel[0].live;
    memcpy(bank[0],panel[0].base.archive,sizeof(Address));
    if (visit>=2) generate(seed,visit);
    else for (unsigned i=1;i<BANKS;++i) memcpy(bank[i],bank[0],sizeof(Address));
    for (unsigned i=0;i<BANKS;++i) {
        Hired *h=&panel[i];
        if (!hired_init(h,seed,SLOTS)) _exit(10);
        if (visit) {
            h->live=inherited;
            h->base.publications=1;
            memcpy(h->base.archive,bank[i],sizeof(Address));
        }
        if (!mind_world(&h->base,0)) _exit(11);
        for (unsigned j=0;j<SLOTS;++j)
            memcpy(bank[i][j],&h->base.world[0].neuron[j].pair[0].program,8);
    }
}
static void io(void *p,size_t n,int send)
{
    unsigned char *s=p;
    while (n) {
        ssize_t k=send ? write(1,s,n) : read(0,s,n);
        if (k<0 && errno==EINTR) continue;
        if (k<=0) _exit(2);
        s+=k;
        n-=k;
    }
}
#define READ(x) io(&(x),sizeof(x),0)
#define SEND(x) io(&(x),sizeof(x),1)

int main(void)
{
    if (box_enter()) _exit(1);
    uint32_t h[4],ack[2]={0x4d494e44u,sizeof panel[0]};
    READ(h);
    if (h[0]!=ack[0] || h[2]!=SLOTS || h[3]) _exit(3);
    SEND(ack);
    unsigned next=0, remaining=0;
    for (;;) {
        unsigned char cmd;
        READ(cmd);
        if (cmd=='Q') _exit(0);
        if (cmd=='W' && !remaining) {
            uint32_t w, price=8*(SLOTS*sizeof(Program)+sizeof(Rule));
            READ(w);
            if (w>=9 || w!=next++) _exit(4);
            birth(h[1],w);
            remaining=2048;
            SEND(price);
        } else if (cmd=='A' && remaining==BITS) {
            SEND(bank);
        } else if (cmd=='P' && remaining) {
            uint16_t q[BANKS+1];
            for (unsigned j=0;j<BANKS;++j) q[j]=hired_predict(&panel[j],&ticks[j]);
            q[BANKS]=ticks[0].legacy;
            SEND(q);
            READ(cmd);
            if (cmd!='0' && cmd!='1') _exit(5);
            uint32_t steps=0;
            for (unsigned j=0;j<BANKS;++j)
                steps+=hired_observe(&panel[j],&ticks[j],cmd-'0');
            SEND(steps);
            priv[BITS-remaining]=cmd-'0';
            if (!--remaining) record();
        } else _exit(6);
    }
}
