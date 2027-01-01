#ifndef HIRING_ROUTER_H
#define HIRING_ROUTER_H

#include "mind.h"

enum { FULL=0, LEGACY=1, LOCAL=2, FROZEN=3, RULE_ONLY=4, COLD=5 };

typedef struct {
    Vec row[4];
} Rule;

typedef struct {
    Mind base;
    Rule live;
    uint32_t arm;
    uint32_t magic;
} Hired;

typedef struct {
    Tick original;
    float weight[MAX_WIDTH];   /* Normalized resident weights at prediction time. */
    float mix;
    uint16_t legacy;
    Vec x[MAX_WIDTH];
} HiredTick;

int hired_init(Hired *, uint32_t seed, uint32_t width);
int hired_valid(const Hired *, uint32_t seed, uint32_t width);
int hired_fork(Hired *, uint32_t arm);
uint16_t hired_predict(const Hired *, HiredTick *);
uint32_t hired_observe(Hired *, HiredTick *, unsigned bit);

#endif
