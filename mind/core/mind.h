#ifndef MIND_H
#define MIND_H
#include <stdint.h>

enum { MAX_WIDTH=16, WORLDS=48, CELLS=128, PERIOD=256 };
typedef float Vec __attribute__((vector_size(16)));

/* Seven gather instructions, optional voice gate, one ear and the coefficients
   of two local update polynomials. These bytes are data, never machine code. */
typedef struct {
    uint8_t tap[7], gate, ear;
    int8_t rate[3], readout[2], hearing[2];
} Program;
_Static_assert(sizeof(Program)==16, "program tariff");

typedef struct {
    Program program;
    Vec memory[CELLS];
    Vec decoder, ear;
    float error;
} Learner;

typedef struct {
    Learner pair[2];
    float hire;
    uint32_t active;
} Neuron;

typedef struct {
    uint64_t history, ticks;
    uint32_t rng, changes;
    Neuron neuron[MAX_WIDTH];
} World;

typedef struct {
    uint32_t magic, version, seed, width, mode, current;
    uint64_t lived, publications;
    uint8_t archive[MAX_WIDTH][8];
    World world[WORLDS];
} Mind;
_Static_assert(sizeof(Mind)<16*1024*1024, "checkpoint bound");

typedef struct {
    Vec voice, reply, heard;
    float p;
    uint32_t address;
} Signal;
typedef struct {
    Signal resident[MAX_WIDTH], trial[MAX_WIDTH];
    float p;
} Tick;
int mind_init(Mind *, uint32_t seed, uint32_t width);
int mind_valid(const Mind *, uint32_t seed, uint32_t width);
int mind_world(Mind *, uint32_t handle);
uint16_t mind_predict(const Mind *, Tick *);
uint32_t mind_observe(Mind *, Tick *, unsigned bit);
#endif
