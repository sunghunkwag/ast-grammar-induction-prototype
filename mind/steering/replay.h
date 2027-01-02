#ifndef STEERING_REPLAY_H
#define STEERING_REPLAY_H

#include "mind.h"

enum { REPLAY_FRESH_BITS = 1600, REPLAY_LIMIT = 4 * 9 * 2048 };

/* Private to one recipient. The cold and replaying cores occupy distinct
   worlds. With archive imports disabled they have identical independent births.
   The harness never serializes or transfers this structure. */
typedef struct {
    Mind mind;
    Tick cycle_tick, fresh_tick;
    uint64_t cycle_history;
    double weight;
    uint32_t budget, spent, seen, cursor;
    uint16_t cycle_q, fresh_q;
    uint8_t pending, past[REPLAY_FRESH_BITS];
} Replay;

_Static_assert(sizeof(Replay) <= 9 * 1024 * 1024, "private replay bound");

int replay_init(Replay *r, unsigned seed, unsigned budget);
void replay_predict(Replay *r, uint16_t out[2]);
void replay_observe(Replay *r, unsigned bit);

#endif
