#ifndef STEERING_POOL_H
#define STEERING_POOL_H

#include "steer.h"

typedef struct {
    double advantage[GENES][16];
    uint8_t preferred[GENES];
    uint32_t phase, ready;
} Pool;

int pool_valid(const Pool *pool);
void preview(Input in);
void credit(Pool *pool, unsigned bucket, unsigned bit);
Policy calibrate(const Pool *pool, Policy task, unsigned mode);

#endif
