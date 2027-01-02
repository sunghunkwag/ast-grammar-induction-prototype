#ifndef STEERING_RATE_H
#define STEERING_RATE_H
#include "steer.h"

enum { LAWS=16 };
typedef struct { float trust[LAWS][MAPS]; uint32_t selected; } Rates;
typedef struct { double gain[LAWS]; uint32_t phase, selected; } Ranking;

int valid_rates(const Rates *r);
int valid_ranking(const Ranking *r);
void rank_forecasts(const Rates *r, Input in);
void rank_observe(Ranking *r, unsigned bit);
void apply_rate(Frame *to, const Frame *from, const Rates *r);
void update_rates(Rates *r, const Frame *from, unsigned bit);

#endif
