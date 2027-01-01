#ifndef TRUST_TWIN_H
#define TRUST_TWIN_H
#include "gate.h"

enum { HEADS=6, WIDTH=8, PACKET=12 };
typedef struct {
    Hired a, b;
    Rule private_rule[WORLDS];
    Policy policy[HEADS];
    History history[WORLDS];
    uint32_t magic, branch, replay, fresh;
    unsigned char past[200];
} Twin;

typedef struct {
    HiredTick a,b;
    Features input;
    Decision d[HEADS];
    uint16_t q[PACKET];
} Output;

int twin_init(Twin *,unsigned);
int twin_valid(const Twin *,unsigned);
int twin_fork(Twin *,unsigned);
int twin_world(Twin *,unsigned);
void forecast(const Twin *,Output *);
unsigned disclose(Twin *,Output *,unsigned);
#endif
