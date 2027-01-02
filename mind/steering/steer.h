#ifndef STEERING_H
#define STEERING_H

#include "mind.h"

enum { MAPS=6, GENES=8, TRIALS=4, HALF=64, WINDOW=128, WIDTH=8 };
enum { LIVE=0, FIXED=1, OPEN=2, LINES=3 };
enum { ALL=0, SCRATCH, FROZEN, SWAP, RESET, CORE, REPLAY, BLEND, UNGATED, ARMS };

typedef struct { uint8_t w[GENES]; } Skill;
typedef struct {
    int8_t bias[GENES];
    uint8_t radius, breadth, rewrite, jump;
} Rule;
typedef struct { Skill skill; Rule rule; } Policy;
_Static_assert(sizeof(Policy)==20, "wire tariff");
typedef struct {
    uint64_t rounds, edits, rewrites, repairs, rejected, rescued, broken;
} Audit;
typedef struct { double gain, harm; unsigned rescued, broken; } Book;
typedef struct {
    Policy parent;
    Rule child;
    Skill trial[TRIALS];
    Book book[TRIALS];
    uint32_t rng, phase;
    Audit audit;
} Search;

typedef struct {
    Vec mean[2];
    uint32_t count[2], ones;
} Cell;
typedef struct {
    Cell map[MAPS][256];
    float trust[MAPS];
} Trace;

typedef struct {
    Vec hidden, delta[MAPS];
    uint32_t addr[MAPS];
    float local[MAPS], weight[MAPS], shift[MAPS];
    uint16_t base;
#ifdef POOLED
    unsigned bucket;
#ifdef RATE
    float support[MAPS], distance[MAPS];
#endif
#endif
} Frame;
#ifdef POOLED
void bucketize(Frame *f);
#endif
typedef struct { uint16_t q[1+TRIALS]; } Predictions;
typedef struct { const Mind *m; const Tick *t; const Frame *f; } Input;

Policy initial(void);
int valid_policy(const Policy *p);
int valid_search(const Search *s);
int valid_trace(const Trace *t);
void features(Frame *f, const Trace *h, const World *w, const Tick *t, uint16_t q);
void record(Trace *h, const Frame *f, unsigned bit);
uint16_t steer(Input in, const Skill *p);
void start_search(Search *s, Policy p, unsigned rng);
void proposals_mode(Search *s, Predictions *out, Input in, unsigned mode);
void learn(Search *s, const Predictions *out, unsigned bit, unsigned mode);
#endif
