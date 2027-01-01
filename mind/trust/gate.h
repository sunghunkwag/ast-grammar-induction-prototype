#ifndef TRUST_GATE_H
#define TRUST_GATE_H

#include "router.h"

typedef struct { float delta[3], scale[3]; } History;
typedef struct { float w[12], g2[12]; } Policy;
typedef struct { float x[12]; float a, b; } Features;
typedef struct { float mix, trust; } Decision;

/* Start with zeroed history and policy. Mask 1 enables past errors, 2
   enables current disagreement, and 3 enables both and their interactions. */
void features(Features *, const History *, const HiredTick *, const HiredTick *);
Decision decide(const Policy *, const Features *, unsigned mask);
uint16_t quantize(float);

/* Only after scoring and revealing the current bit. */
void advance(History *, const Features *, unsigned bit);
void adapt(Policy *, const Features *, Decision, unsigned bit, unsigned mask, int frozen);

#endif
