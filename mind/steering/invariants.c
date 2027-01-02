/* Mechanical unit tests only. No data files or evaluation streams are used. */
#include "box.h"
#include "steer.h"
#include <math.h>
#include <string.h>
#include <unistd.h>

#define CHECK(x) do { if (!(x)) _exit(__LINE__); } while (0)

static Mind a, b;
static Trace h, other;
static const Skill active = {{15, 15, 15, 15, 15, 15, 15, 15}};

static void interventions(void)
{
    CHECK(mind_init(&a, 19, WIDTH) && mind_world(&a, 0));
    Tick tick = {0};
    uint16_t q = mind_predict(&a, &tick);
    CHECK(q == 32768);
    memcpy(&b, &a, sizeof a);
    Tick saved;
    memcpy(&saved, &tick, sizeof tick);
    Frame f;
    Input in = {&a, &tick, &f};
    memset(&h, 0, sizeof h);
    /* Cold start and singleton abstention, then actual evidence for 1. */
    for (unsigned n = 0; n < 2; ++n) {
        features(&f, &h, a.world, &tick, q);
        CHECK(steer(in, &active) == q);
        record(&h, &f, 1);
    }
    features(&f, &h, a.world, &tick, q);
    CHECK(valid_trace(&h) && steer(in, &active) > q);
    Skill off = active;
    off.w[6] = 0;
    CHECK(steer(in, &off) == q);
    off = active;
    memset(off.w, 0, MAPS);
    CHECK(steer(in, &off) == q);

    /* Hold class frequencies, trust, anchor and all neural state fixed.
       Swapping only successful and failed centroids must reverse the effect. */
    memset(&h, 0, sizeof h);
    Cell *c = &h.map[0][0];
    c->count[0] = c->count[1] = c->ones = 8;
    c->mean[1][0] = 1;
    c->mean[0][0] = -1;
    features(&f, &h, a.world, &tick, q);
    CHECK(f.shift[0] == 0 && steer(in, &active) > q);
    off = active;
    off.w[7] = 0;
    CHECK(steer(in, &off) == q);
    c->mean[1][0] = -1;
    c->mean[0][0] = 1;
    features(&f, &h, a.world, &tick, q);
    CHECK(steer(in, &active) < q);

    /* Support at radius three, exact native forecast outside the ball. */
    c->ones = 16;
    c->mean[0][0] = c->mean[1][0] = 3;
    features(&f, &h, a.world, &tick, q);
    CHECK(f.weight[0] > 0 && steer(in, &active) > q);
    c->mean[0][0] = c->mean[1][0] = 3.01f;
    features(&f, &h, a.world, &tick, q);
    CHECK(f.weight[0] == 0 && steer(in, &active) == q);
    CHECK(!memcmp(&a, &b, sizeof a));
    CHECK(!memcmp(&tick, &saved, sizeof tick));
}

static void aging(void)
{
    CHECK(mind_init(&a, 19, WIDTH) && mind_world(&a, 0));
    memset(&h, 0, sizeof h);
    Cell *c = &h.map[0][0];
    c->count[0] = 4095;
    c->count[1] = 4097;
    c->ones = 8192;
    CHECK(valid_trace(&h));
    Tick tick = {0};
    Frame f;
    uint16_t q = mind_predict(&a, &tick);
    features(&f, &h, a.world, &tick, q);
    CHECK(f.shift[0] == 10);
    record(&h, &f, 1);
    CHECK(c->count[0] == 2047 && c->count[1] == 2049);
    CHECK(c->ones == 4096 && valid_trace(&h));
    ++c->ones;
    CHECK(!valid_trace(&h));
    --c->ones;
    c->count[0] = UINT32_MAX;
    CHECK(!valid_trace(&h));
    c->count[0] = 2047;
    c->mean[1][0] = NAN;
    CHECK(!valid_trace(&h));
    c->mean[1][0] = 0;
    h.trust[MAPS - 1] = INFINITY;
    CHECK(!valid_trace(&h));
}

static void rename_handle(void)
{
    CHECK(mind_init(&a, 23, WIDTH) && mind_world(&a, 0));
    CHECK(mind_init(&b, 23, WIDTH) && mind_world(&b, WORLDS - 1));
    memset(&h, 0, sizeof h);
    memset(&other, 0, sizeof other);
    Tick t = {0}, u = {0};
    unsigned changed = 0;
    for (unsigned i = 0; i < 2 * PERIOD; ++i) {
        unsigned bit = (i ^ (i >> 2)) & 1;
        uint16_t q = mind_predict(&a, &t);
        CHECK(q == mind_predict(&b, &u));
        Frame f, g;
        features(&f, &h, &a.world[a.current], &t, q);
        features(&g, &other, &b.world[b.current], &u, q);
        CHECK(!memcmp(&f, &g, sizeof f));
        uint16_t p = steer((Input){&a, &t, &f}, &active);
        CHECK(p && p == steer((Input){&b, &u, &g}, &active));
        changed += p != q;
        record(&h, &f, bit);
        record(&other, &g, bit);
        mind_observe(&a, &t, bit);
        mind_observe(&b, &u, bit);
    }
    CHECK(changed && valid_trace(&h) && !memcmp(&h, &other, sizeof h));
    CHECK(!memcmp(&a.world[a.current], &b.world[b.current], sizeof(World)));
}

static void validation(void)
{
    Policy p = initial();
    CHECK(valid_policy(&p));
    p.rule.bias[0] = -7;
    CHECK(!valid_policy(&p));
    p = initial();
    p.skill.w[GENES - 1] = 16;
    CHECK(!valid_policy(&p));
    Search s;
    start_search(&s, initial(), 0);
    CHECK(valid_search(&s));
    s.book[TRIALS - 1].harm = NAN;
    CHECK(!valid_search(&s));
    s.book[TRIALS - 1].harm = 0;
    s.phase = WINDOW;
    CHECK(!valid_search(&s));
    s.phase = 0;
    s.child.radius = 0;
    CHECK(!valid_search(&s));
}

/* Drive actual proposals. For the ledger only, substitute known forecast
   pairs so the second family's descendant wins both halves unambiguously. */
static void inheritance(unsigned mode)
{
    CHECK(mind_init(&a, 31, WIDTH) && mind_world(&a, 0));
    Tick tick = {0};
    Frame f;
    memset(&h, 0, sizeof h);
    uint16_t q = mind_predict(&a, &tick);
    features(&f, &h, a.world, &tick, q);
    Input in = {&a, &tick, &f};
    Search s;
    Policy p = initial();
    start_search(&s, p, 1);  /* The first rewrite changes proposal breadth. */
    Skill chosen = {0};
    for (unsigned i = 0; i < WINDOW; ++i) {
        Predictions predictions = {0};
        proposals_mode(&s, &predictions, in, mode);
        CHECK(valid_search(&s) && s.phase == i);
        CHECK(!memcmp(&p, &s.parent, sizeof p));
        CHECK((memcmp(&s.child, &p.rule, sizeof(Rule)) == 0) == (mode == FIXED));
        if (!i) chosen = s.trial[2];
        if (i == HALF) {
            CHECK(!memcmp(&chosen, &s.trial[1], sizeof chosen));
            for (unsigned j = 0; j < TRIALS; j++) {
                const Book *b = &s.book[j];
                CHECK(!b->gain && !b->harm && !b->rescued && !b->broken);
            }
        }
        for (unsigned j = 0; j <= (i < HALF ? TRIALS : 2); ++j)
            CHECK(predictions.q[j] == q);
        Predictions evidence = {{16384, 24576, 16384, 16384, 16384}};
        evidence.q[i < HALF ? 3 : 2] = 49152;
        learn(&s, &evidence, 1, mode);
    }
    CHECK(valid_search(&s) && !s.phase && s.audit.rounds == 1);
    CHECK(s.audit.edits == 1 && s.audit.rescued == HALF && !s.audit.broken);
    CHECK(!memcmp(&chosen, &s.parent.skill, sizeof chosen));
    CHECK(!memcmp(&s.child, &s.parent.rule, sizeof(Rule)));
    CHECK(s.audit.rewrites == (mode == LIVE));
    CHECK((s.parent.rule.breadth != p.rule.breadth) == (mode == LIVE));
    /* The following round must actually use the accepted edit strategy. */
    Predictions next;
    proposals_mode(&s, &next, in, mode);
    for (unsigned i = 0; i < TRIALS; i++) {
        unsigned edits = 0;
        for (unsigned j = 0; j < GENES; j++)
            edits += s.trial[i].w[j] != chosen.w[j];
        CHECK(edits == (i < 2 ? s.parent.rule.breadth : s.child.breadth));
    }
}

/* Net savings can mask a new error. Only OPEN may accept that trade. */
static void regression(unsigned mode)
{
    Search s;
    Policy p = initial();
    start_search(&s, p, 11);
    for (unsigned j = 0; j < TRIALS; ++j) s.trial[j] = p.skill;
    s.trial[0].w[0] += 2;
    for (unsigned i = 0; i < HALF; ++i) {
        Predictions evidence = {{32768, i ? 49152 : 32767, 32768, 32768, 32768}};
        learn(&s, &evidence, 1, mode);
    }
    CHECK(s.phase == HALF && s.audit.repairs == (mode != OPEN));
    CHECK(s.trial[0].w[0] == p.skill.w[0] + (mode == OPEN ? 2 : 1));
    for (unsigned i = 0; i < HALF; ++i) {
        Predictions evidence = {{32768, i ? 49152 : 32767, 32768}};
        learn(&s, &evidence, 1, mode);
    }
    CHECK(valid_search(&s));
    CHECK(s.audit.rejected == (mode != OPEN));
    CHECK(s.audit.edits == (mode == OPEN));
    CHECK(s.parent.skill.w[0] == p.skill.w[0] + (mode == OPEN ? 2 : 0));
}

int main(void)
{
    CHECK(box_enter() == 0);
    interventions();
    aging();
    rename_handle();
    validation();
    inheritance(LIVE);
    inheritance(FIXED);
    regression(LIVE);
    regression(OPEN);
    _exit(0);
}
