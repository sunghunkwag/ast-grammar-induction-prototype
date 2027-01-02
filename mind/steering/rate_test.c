#include "rate.h"
#include "box.h"
#include <string.h>
#include <math.h>
#include <unistd.h>

static Trace trace;
static Rates rates;
static Ranking ranking;
static Mind m;
#define CHECK(x) do { if (!(x)) _exit(__LINE__); } while (0)

int main(void)
{
    if (box_enter()) _exit(1);
    CHECK(mind_init(&m,3,WIDTH) && mind_world(&m,0));
    for (unsigned i=0;i<4*WINDOW;i++) {
        Tick tick;
        Frame f,alt;
        unsigned q=mind_predict(&m,&tick);
        features(&f,&trace,m.world,&tick,q);
        rates.selected=0;
        apply_rate(&alt,&f,&rates);
        CHECK(!memcmp(&f,&alt,sizeof f));
        rank_forecasts(&rates,(Input){&m,&tick,&f});
        unsigned b=(i%7==1 || i%11==0);
        update_rates(&rates,&f,b);
        record(&trace,&f,b);
        rank_observe(&ranking,b);
        CHECK(valid_ranking(&ranking) && valid_rates(&rates));
        CHECK(!memcmp(trace.trust,rates.trust[0],sizeof trace.trust));
        if (i<WINDOW-1) CHECK(!ranking.selected);
        mind_observe(&m,&tick,b);
    }
    CHECK(memcmp(rates.trust[0],rates.trust[1],sizeof trace.trust));
    rates.selected=LAWS;
    CHECK(!valid_rates(&rates));
    ranking.gain[1]=NAN;
    CHECK(!valid_ranking(&ranking));
    _exit(0);
}
