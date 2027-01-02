#include "box.h"
#include "replay.h"
#include <string.h>
#include <unistd.h>

#define CHECK(x) do { if (!(x)) _exit(__LINE__); } while (0)

static Replay r;
static Mind solo;

int main(void)
{
    CHECK(box_enter() == 0);
    CHECK(!replay_init(&r, 3, REPLAY_LIMIT + 1));
    for (unsigned g = 0; g <= 4; ++g) {
        const unsigned budget = 18432 * g;
        CHECK(replay_init(&r, 3, budget));
        CHECK(mind_init(&solo, 3, 8) && mind_world(&solo, 0));
        uint16_t p[2];
        uint64_t history = 0, cycle = 0;
        unsigned cursor = 0, spent = 0;
        double weight = 0.5;
        for (unsigned n = 1; n <= REPLAY_FRESH_BITS; ++n) {
            Tick t;
            replay_predict(&r, p);
            CHECK(r.fresh_q == mind_predict(&solo, &t));
            CHECK(p[0] && p[1]);
            CHECK(p[1] == (unsigned)(p[0]*weight + r.fresh_q*(1-weight) + .5));
            if (!budget) CHECK(p[0] == r.fresh_q && p[1] == p[0]);
            unsigned bit = (n ^ (n >> 3) ^ (n >> 5)) & 1;
            double a = weight * (bit ? p[0] : 65536-p[0]);
            double b = (1-weight) * (bit ? r.fresh_q : 65536-r.fresh_q);
            weight = (1 + 126 * (a / (a+b))) / 128;
            replay_observe(&r, bit);
            mind_observe(&solo, &t, bit);
            history = (history << 1) | bit;
            while (spent < (uint64_t)n * budget / REPLAY_FRESH_BITS) {
                unsigned i = ++cursor;
                cycle = (cycle << 1) | ((i ^ (i >> 3) ^ (i >> 5)) & 1);
                if (cursor == n) cursor = 0;
                ++spent;
            }
            CHECK(r.cycle_history == cycle && r.cursor == cursor);
            CHECK(r.spent == spent && r.seen == n);
            CHECK(r.mind.world[0].ticks == spent+n);
            CHECK(r.mind.world[0].history == history);
            CHECK(r.mind.world[1].ticks == n);
            CHECK(r.mind.lived == spent+2*n);
            CHECK(!memcmp(&r.mind.world[1], &solo.world[0], sizeof(World)));
        }
        CHECK(r.spent == budget);
        replay_predict(&r, p);
        CHECK(!p[0] && !p[1]);
        replay_observe(&r, 0);
        CHECK(r.seen == REPLAY_FRESH_BITS);
    }
    _exit(0);
}
