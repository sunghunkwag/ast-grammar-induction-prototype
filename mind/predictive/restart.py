"""Reconstruct the last donor and check a mid-support restart on home zero."""
from hashlib import sha256
from struct import Struct
import time
import subprocess

from compare import cpu, digest
from coupled.run import path
from hiring.controls import check
from judge.coupled import CoupledSession


SEED = 16
OFFSET = 2624
SPLIT = 81
PACKET = Struct("<27H")


def verify_wake(state, metadata, streams, record):
    """Verify all published home visits and reproduce the observer's first support."""
    start, used = time.monotonic(), cpu()
    check(len(streams) == 9 and all(len(data) >= 1024 for data in streams)
          and len(streams[0]) >= OFFSET+200, "Incomplete home streams")
    check(metadata["seed"] == SEED and len(metadata["states"]) == 4
          and len(metadata["homes"]) == 36
          and sha256(state).hexdigest() == metadata["states"][-1], "Wrong donor checkpoint")
    checkpoint_hash = digest(path(SEED))
    steps, reconstructed = 0, []
    with CoupledSession(SEED) as clean:
        for g in range(4):
            offset = 256*g
            for w, stream in enumerate(streams):
                result = clean.score(stream[offset:offset+256], w)
                steps += result["steps"]
                check(dict(seed=SEED, generation=g+1, world=w, **result)
                      == metadata["homes"][9*g+w], f"Changed donor visit {g+1}/{w}")
            rebuilt = clean.snapshot()
            reconstructed.append(sha256(rebuilt).hexdigest())
            check(reconstructed[-1] == metadata["states"][g], f"Changed donor state {g+1}")
    check(rebuilt == state, "Final reconstructed state differs from the saved donor")

    # Handle 9 is an empty private store. Both segments use only home zero's bytes.
    data = streams[0][OFFSET:OFFSET+200]
    with CoupledSession(SEED, rebuilt, arm="pool") as live:
        prefix = live.score(data[:SPLIT], 9, trace=True)
        middle = live.snapshot()
        uninterrupted = live.score(data[SPLIT:], 9, trace=True)
        final = live.snapshot()
        live.start(9)
        synchronized = live.snapshot()
    with CoupledSession(SEED, middle) as restored:
        check(restored.snapshot() == middle, "Restart altered the support state")
        suffix = restored.score(data[SPLIT:], 9, trace=True)
        check(suffix == uninterrupted and restored.snapshot() == final,
              "Restart changed subsequent forecasts or state")
        restored.start(9)
        check(restored.snapshot()==synchronized, "Sync changed restart equivalence")
    with CoupledSession(SEED,rebuilt,arm="pool") as unsplit:
        single=unsplit.score(data,9,trace=True)
        original=unsplit.snapshot()
        unsplit.start(9)
        check(unsplit.snapshot()==synchronized,"Equivalent save points differ")
        steps+=single["steps"]
    off,size,source=map(int,subprocess.check_output(["build/predictive_layout"]).split())
    check(size==64 and original[:off]==final[:off] and original[off+size:]==final[off+size:]
          and final[off:off+size]==middle[source:source+size] and
          synchronized[off:off+size]==original[source:source+size],
          "Unexpected difference outside the active rule cache")
    steps += prefix["steps"] + uninterrupted["steps"] + suffix["steps"]
    packets = prefix["packets"] + suffix["packets"]
    trace = sha256(b"".join(PACKET.pack(*p) for p in packets)).hexdigest()
    final_hash = sha256(original).hexdigest()
    check(packets==single["packets"] and len(packets) == 1600 and trace == record["baseline"]
          and final_hash == record["final_sha256"], "Restart differs from unsplit observer")
    check(steps == 256*(36*256+400+200-SPLIT), "Incorrect physical restart work")
    return dict(seed=SEED, checkpoint_sha256=checkpoint_hash, reconstructed=reconstructed,
                state_sha256=reconstructed[-1], matched_donor_states=4, matched_home_visits=36,
                support_offset=OFFSET, split_bytes=SPLIT, restart_sha256=sha256(middle).hexdigest(),
                suffix_sha256=suffix["all_sha256"], next_predictions=len(suffix["packets"]),
                baseline=trace, final_sha256=final_hash, identical_state=True, steps=steps,
                split_sha256=sha256(final).hexdigest(), synchronized_sha256=sha256(synchronized).hexdigest(),
                cache_offset=off, cache_size=size, active_offset=source,
                cache_differences=sum(a!=b for a,b in zip(original[off:off+size],final[off:off+size])),
                cpu_s=cpu()-used, elapsed_s=time.monotonic()-start)
