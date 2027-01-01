#ifndef FUSION_GENERATE_H
#define FUSION_GENERATE_H
#include "twin.h"

enum { POOL, AGREE, RESIDUAL, POOL_FIXED, AGREE_FIXED, RESIDUAL_FIXED,
       RECENT, SHUFFLE, UNIFORM, PRIVATE, JOINT, LAGS=64, BLOCK=256, VISIT=2048 };
typedef struct { float v[LAGS]; } Code;
typedef struct {
    unsigned count;
    uint64_t history;
    double x[LAGS],xy[2][LAGS],y[2],yy[2];
} Moments;
typedef struct {
    Code mean[WORLDS][2], last, policy[3];
    unsigned visits[WORLDS];
} Library;
typedef struct {
    Code prior, local;
    unsigned arm, blocks, rng, proposals, changes;
} Generator;

void sample_moment(Moments *,unsigned bit,float prediction);
void estimate(const Moments *,Code out[2]);
void publish(Library *,unsigned slot,const Code codes[2]);
void synthesize(Generator *,const Library *,unsigned seed,unsigned arm,Mind *);
void rewrite(Generator *,const Code codes[2],World *);
#endif
