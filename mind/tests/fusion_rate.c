/* Use the worker's private start and update paths without its command loop. */
#define main fusion_worker_main
#include "../fusion/worker.c"
#undef main

enum { SPEECH_BITS=65536*8, DONOR_BITS=2*VISIT, SEED=97 };
static uint16_t predictions[SPEECH_BITS];

int main(void)
{
    if (box_enter()) _exit(1);
    unsigned char command;
    READ(command);
    if (command!='J' && command!='P') _exit(3);
    Twin *m=&s.twin;
    s.version=VERSION_CODE;
    s.arm=JOINT;
    if (!twin_init(m, SEED)) _exit(6);
    uint64_t donor_steps=0, target_steps=0, checksum=0, changes=0;
    for (unsigned i=0; i<SPEECH_BITS; ++i) {
        if (i==0 || i==VISIT) start(i/VISIT);
        if (i==DONOR_BITS) {
            if (s.lib.visits[0]!=1 || s.lib.visits[1]!=1) _exit(8);
            s.arm=command=='J' ? JOINT : POOL;
            if (!twin_fork(m, 0)) _exit(9);
            start(2);
        }
        forecast(m, &o);
        predictions[i]=o.q[0];
        checksum+=o.q[0];
        /* The pipe carries one bit per byte. Read only after forecasting. */
        unsigned char bit;
        READ(bit);
        if (bit>1) _exit(7);
        unsigned steps=advance_tick(bit, bit, 0);
        if (i<DONOR_BITS) donor_steps+=steps;
        else target_steps+=steps;
    }
    if (!valid(SEED)) _exit(5);
    for (unsigned w=0; w<3; ++w)
        changes+=(uint64_t)m->a.base.world[w].changes+m->b.base.world[w].changes;
    uint64_t ledger[]={donor_steps, target_steps, checksum, changes, s.visits, s.blocks,
                       s.sampled, s.gen.proposals, s.gen.changes};
    SEND(ledger);
    SEND(predictions);
    _exit(0);
}
