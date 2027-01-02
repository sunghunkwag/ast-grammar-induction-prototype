"""Read-only replay of the public pilot and a separate zero-history control."""
import argparse
import fcntl
import json
import multiprocessing
import os
from pathlib import Path
import signal
from statistics import fmean

from . import panel, report
from .client import Client
from .run import digest, trace_hash, stop, worker_init

TICKS = dict(donor=9*4*256*8, recipient_fresh=24*1600, cycle_fresh=24*1600,
             cycle_extra=6*10*18432, retention=18*512, wake=2*512)
COUNTERS = ("rounds", "edits", "rewrites", "repairs", "rejected", "rescued", "broken")


def check(ok, label):
    if not ok:
        raise ValueError(f"Audit failed for {label}")


def verify_seed(folder, variant, audit, donors, targets, rows):
    s = audit["seed"]
    opt = {} if variant == "first" else {"variant": variant}
    saved = (folder / f"seed-{s:02d}.state").read_bytes()
    check(len(audit["visits"]) == 4 and audit.get("variant", "first") == variant, (s, "visits"))
    check(audit["state_bytes"] == len(saved) and
          digest(saved) == audit["visits"][-1]["sha256"], (s, "checkpoint"))
    check(audit["native_ticks"] == TICKS and audit["native_steps"] == 16 * sum(TICKS.values()),
          (s, "native work"))
    early, retention, cold = {}, {}, {}
    with Client(s, **opt) as c:
        empty = c.snapshot()
        check(c.stats()["lived"] == 0, (s, "birth"))
        for t, stream in targets.items():
            base = c.target(stream)
            for p in report.PREFIXES:
                check(base["full", p] == base["reset", p] and
                      base["scratch", p] == base["frozen", p] == base["swap", p] and
                      base["core", p] == base["replay", p] == base["blend", p], (s, t, p, "cold twins"))
                for g in report.GENERATIONS:
                    for a in ("scratch", "core"):
                        check(base[a, p] == rows[g, t, a, p].raw, (s, g, t, a, p, "cold control"))
            cold[t] = base["full", 200]
        check(c.snapshot() == empty, (s, "cold isolation"))

        for g, visit in enumerate(audit["visits"], 1):
            losses = []
            for i, stream in enumerate(donors):
                if g == 2:
                    q = c.probe(stream[256:320], i)
                    changes = sum(x != y for x, y in zip(early[i], q, strict=True))
                    retention[panel.DONORS[i]] = dict(before=trace_hash(early[i]),
                                                      after=trace_hash(q), changed=changes)
                losses.append(c.score(stream[(g-1)*256:g*256], i)["raw_bits"])
                if g == 1:
                    early[i] = c.probe(stream[256:320], i)
            snap = c.snapshot()
            stats = json.loads(json.dumps(c.stats()))
            check(visit == dict(generation=g, donor_raw_bits=losses, sha256=digest(snap), stats=stats)
                  and stats["lived"] == 18432*g, (s, g, "visit"))
            for t, stream in targets.items():
                scores = c.target(stream)
                for a in report.ARMS:
                    for p in report.PREFIXES:
                        check(scores[a, p] == rows[g, t, a, p].raw, (s, g, t, a, p, "loss"))
            check(c.snapshot() == snap, (s, g, "isolation"))
        check(retention == audit["retention"] and snap == saved, (s, "retention or checkpoint"))
        suffix = donors[-1][1024:1088]
        reference = c.score(suffix, 8, trace=True)["probs"]
        post = c.snapshot()
        check(trace_hash(reference) == audit["wake"] and digest(post) == audit["post_wake_state"],
              (s, "continuation"))
    with Client(s, saved, **opt) as restored:
        check(restored.score(suffix, 8, trace=True)["probs"] == reference and restored.snapshot() == post,
              (s, "restart"))
    return cold


def verify(folder, variant):
    donors, targets = panel.load()
    targets = dict(zip(panel.TARGETS, [t[:200] for t in targets], strict=True))
    audits = [json.loads(row) for row in (folder / "audit.jsonl").read_text().splitlines()]
    check([a["seed"] for a in audits] == list(report.SEEDS), "audit membership")
    with (folder / "results.csv").open() as stream:
        data, names = report.read(stream)
    check(names == sorted(targets), "target membership")
    by_seed = {s: {} for s in report.SEEDS}
    for (s, g, t, a, p), row in data.items():
        extra = 18432 * g
        if a in ("blend", "replay"):
            extra = extra * p // 200
        check(row.program == (2216 if variant == "rate" else 2208) and row.steps == 16 * (16*p + extra), (s, g, t, a, p, "tariff"))
        by_seed[s][g, t, a, p] = row
    jobs = [(folder, variant, a, [d[:1088] for d in donors], targets, by_seed[a["seed"]]) for a in audits]
    with multiprocessing.get_context("spawn").Pool(2, initializer=worker_init) as pool:
        cold = dict(zip(report.SEEDS, pool.starmap(verify_seed, jobs, chunksize=1), strict=True))
        pool.close()
        pool.join()

    changed = [r["changed"] for a in audits for r in a["retention"].values()]
    print(f"# Independent replay of the {variant} run\n")
    print(f"All {len(data):,} losses and tariffs, 64 donor passes, 16 saved states and "
          "16 continuation traces and updated states reproduced exactly. "
          f"{changed.count(0)}/144 routed probes matched after eight other visits. "
          f"{sum(changed):,} of {len(changed)*512:,} probabilities changed.\n")
    print("Cumulative donor program counters across 16 seeds. Rescued and broken count "
          "hard decisions flipped on validation by accepted edits.\n")
    print("| Program | " + " | ".join(COUNTERS) + " |")
    print("|---|" + "---:|" * len(COUNTERS))
    for arm in ("full", "frozen", "ungated"):
        totals = [sum(a["visits"][-1]["stats"][arm][k] for a in audits) for k in COUNTERS]
        print(f"| {arm} | " + " | ".join(map(str, totals)) + " |")

    print("\n## Exploratory raw losses after 200 bytes\n")
    print("Fresh full evolves locally from the original task and controller with zero donor history. "
          "It matched fresh reset. Fresh scratch and core each matched their registered scores at every "
          "generation and prefix. Positive savings favor generation 4. These descriptive comparisons "
          "exclude program and training charges and do not affect the registered decision.\n")
    print("| Target | Fresh full | G4 full | G4 reset | G4 scratch | G4 core | Full saving | Reset saving |")
    print("|---|" + "---:|" * 7)
    for t, subset in [(name, [name]) for name in targets] + [("Mean", targets)]:
        fresh = fmean(cold[s][name] for s in report.SEEDS for name in subset)
        values = [fmean(data[s, 4, name, a, 200].raw for s in report.SEEDS for name in subset)
                  for a in ("full", "reset", "scratch", "core")]
        row = [fresh, *values, fresh - values[0], fresh - values[1]]
        print(f"| {t} | " + " | ".join(f"{x:.6f}" for x in row) + " |")
    print("\n## All 96 fresh full losses in raw bits\n")
    print("| Seed | " + " | ".join(targets) + " |")
    print("|---|" + "---:|" * len(targets))
    for s in report.SEEDS:
        print(f"| {s} | " + " | ".join(str(cold[s][t]) for t in targets) + " |")
    print(f"\nReplay used {sum(a['native_steps'] for a in audits):,} native steps. The extra cold control "
          f"used {16*6*2*1600*16:,} native steps. Reproduce from the mind directory with "
          f"`python3 -m steering.verify RUN_DIRECTORY --variant {variant}`.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--variant", choices=("first", "pooled", "rate"), default="first")
    args = parser.parse_args()
    os.environ["OPENBLAS_NUM_THREADS"] = "1"
    signal.signal(signal.SIGTERM, stop)
    with Path("local/comparison.lock").open("a+") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        lock.seek(0)
        lock.truncate()
        print(os.getpid(), file=lock, flush=True)
        verify(args.folder, args.variant)
