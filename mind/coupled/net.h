#ifndef COUPLED_NET_H
#define COUPLED_NET_H
#include "twin.h"
enum { RES=2*WIDTH, OWN=1+3*RES, DIM=OWN+RES*(RES-1), GROUP=5, RULES=3,
       COUNT=GROUP*RULES, HISTORY=64, BLOCKS=(DIM+3)/4, COST=5504+32*DIM };
typedef union { float scalar[4*BLOCKS]; Vec v[BLOCKS]; } Coeff;
typedef struct { Coeff w, sum; } Readout;
typedef struct { float h[HISTORY][RES]; unsigned pos; } Delay;
typedef struct {
    Readout head[COUNT];
    Delay private[WORLDS];
    unsigned magic;
} Layer;
typedef struct {
    Coeff f[3];
    float inv[3], prob[COUNT];
    uint16_t q[COUNT];
} Pass;
void layer_init(Layer *);
void layer_fork(Layer *);
int layer_valid(const Layer *);
void listen(const Layer *, unsigned, const Output *, Pass *);
void update_layer(Layer *, unsigned, const Pass *, unsigned bit, int target, int replay);
#endif
