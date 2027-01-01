#ifndef LENS_ROUTE_H
#define LENS_ROUTE_H
#include "twin.h"

enum { METHODS=3, SELECTORS=9, OUTPUTS=10 };
typedef struct {
    float fast[WIDTH], slow[WIDTH];
    float a[WIDTH][CELLS], b[WIDTH][CELLS];
} Evidence;
typedef struct {
    float x[WIDTH][METHODS][12];
    float gap[WIDTH], weight[WIDTH], z[WIDTH], p[SELECTORS];
    float t[SELECTORS][WIDTH], slope[SELECTORS][WIDTH];
    uint16_t q[OUTPUTS];
} Routing;

void route(const Twin *m, const Output *o, const Evidence *history,
           const Policy policy[SELECTORS], Routing *r);
void reward(const Output *o, Evidence *history, Policy policy[SELECTORS],
            const Routing *r, unsigned bit, int branch, int replay);
#endif
