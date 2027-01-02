#include "replay.h"
#include <string.h>

enum { CYCLE = 0, FRESH = 1 };

int replay_init(Replay *r, unsigned seed, unsigned budget)
{
    if (budget > REPLAY_LIMIT) return 0;
    memset(r, 0, sizeof *r);
    r->budget = budget;
    r->weight = 0.5;
    if (!mind_init(&r->mind, seed, 8)) return 0;
    r->mind.mode = 1;
    return mind_world(&r->mind, CYCLE) && mind_world(&r->mind, FRESH);
}

void replay_predict(Replay *r, uint16_t out[2])
{
    if (r->pending || r->seen >= REPLAY_FRESH_BITS) {
        out[0] = out[1] = 0;
        return;
    }
    mind_world(&r->mind, CYCLE);
    r->cycle_q = mind_predict(&r->mind, &r->cycle_tick);
    mind_world(&r->mind, FRESH);
    r->fresh_q = mind_predict(&r->mind, &r->fresh_tick);
    out[0] = r->cycle_q;
    out[1] = (uint16_t)(r->weight * r->cycle_q +
                        (1 - r->weight) * r->fresh_q + 0.5);
    r->pending = 1;
}

void replay_observe(Replay *r, unsigned bit)
{
    if (!r->pending || bit > 1) return;
    r->pending = 0;

    /* Only fresh forecasts compete. Bayesian update followed by symmetric
       switching with probability 1/128 allows recovery after a regime shift. */
    double a = r->weight * (bit ? r->cycle_q : 65536 - r->cycle_q);
    double b = (1 - r->weight) * (bit ? r->fresh_q : 65536 - r->fresh_q);
    r->weight = (1 + 126 * (a / (a + b))) / 128;

    mind_observe(&r->mind, &r->fresh_tick, bit);
    mind_world(&r->mind, CYCLE);
    mind_observe(&r->mind, &r->cycle_tick, bit);
    r->past[r->seen++] = (uint8_t)bit;

    /* Spend only the earned budget. Keep a continuous cyclic training history
       and restore the real prefix context before each scored prediction. */
    const unsigned due = r->budget * r->seen / REPLAY_FRESH_BITS;
    World *w = &r->mind.world[CYCLE];
    uint64_t history = w->history;
    w->history = r->cycle_history;
    while (r->spent < due) {
        Tick t;
        mind_predict(&r->mind, &t);
        mind_observe(&r->mind, &t, r->past[r->cursor]);
        r->cursor = (r->cursor + 1) % r->seen;
        ++r->spent;
    }
    r->cycle_history = w->history;
    w->history = history;
}
