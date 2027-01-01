"""Resumable four-generation comparison on the fifteen development streams."""
import csv
from hashlib import sha256
import json
import multiprocessing
from pathlib import Path
import signal
import time

from checkpoint import load, save
from compare import MANIFEST, cpu, digest, lock
from coupled.controls import PROOF, version
from coupled.stats import ARMS, GENERATIONS, PROGRAM_BITS, SEEDS, WORLDS
from hiring.controls import check
from hiring.run import interrupt, receipt, worker_start
from judge.coupled import CoupledSession, HEADS as WIRE_HEADS


ROOT = Path("local/coupled")
DEST = Path("coupled/results")
PREVIOUS = Path("fusion/results")
METHODS = ("ada", "norm", "shrink")
SUFFIXES = ("", "_self", "_delay", "_reset", "_frozen")
HEADS = tuple(m+s for m in METHODS for s in SUFFIXES)
HOMES = range(9)
STAGES = ("pool", "joint", "solo", "solo_local")
BASELINES = ("pool", "joint", "transfer", "cold", "solo", "solo_blend", "solo_local")
# A physical branch can score multiple arms. Count the actual work only once.
READOUTS = {
    "pool": (("pool", "joint"),) + tuple((a, a) for a in HEADS),
    "joint": (("joint", "joint"), ("transfer", "transfer"), ("cold", "cold")),
    "solo": (("solo", "transfer"), ("solo_blend", "joint")),
    "solo_local": (("solo_local", "joint"),) + tuple(("solo_"+m, m) for m in METHODS),
}
TABLES = ("targets", "traces", "retention", "states", "work", "homes")


def path(seed):
    return ROOT / f"seed-{seed:02}.ckpt"


def protocol():
    files = version()
    proof = json.loads(PROOF.read_text())
    check(proof["passed"] is True and proof["files"] == files, "Run coupled controls first")
    labels = [a for pairs in READOUTS.values() for a, _ in pairs]
    check(HEADS == WIRE_HEADS and len(labels) == len(ARMS) == 25 and set(labels) == set(ARMS)
          and PROGRAM_BITS == 14752 and tuple(WORLDS) == tuple(range(9, 15)),
          "Unexpected coupled comparison")
    sources = [MANIFEST, Path("coupled/run.py"), Path("coupled/stats.py"),
               Path("coupled/PLAN.md"), Path("coupled/Makefile"),
               Path("judge/coupled.py"), Path("compare.py"), Path("checkpoint.py"),
               Path("hiring/run.py"), Path("hiring/controls.py"), Path("hiring/stats.py"),
               Path("lens/stats.py")]
    sources.extend(PREVIOUS / f"{name}.csv" for name in ("donors", "traces", "retention", "targets"))
    return {**files, **{str(p): digest(p) for p in sources}}


def inputs():
    """Check the exact bytes read, and never open a non-development stream."""
    streams = {}
    with MANIFEST.open() as f:
        for row in csv.DictReader(f, delimiter="\t"):
            w = int(row["id"])
            if w not in range(15):
                continue
            data = Path(f"worlds/data/{w:02d}.bin").read_bytes()
            check(w not in streams and len(data) >= (1024 if w in HOMES else 200)
                  and sha256(data).hexdigest() == row["sha256"], f"Invalid stream {w}")
            streams[w] = data
    check(set(streams) == set(range(15)), "Incomplete development manifest")
    return streams


def refs(seed):
    """Original packet digests and raw score columns, independent of the new program price."""
    traces, scores = {}, {}
    for name, accepted in (("donors", ("home",)), ("retention", ("retention",)),
                           ("traces", STAGES), ("targets", BASELINES)):
        with (PREVIOUS / f"{name}.csv").open() as f:
            for r in csv.DictReader(f):
                arm = r.get("arm", accepted[0])
                if int(r["seed"]) != seed or arm not in accepted:
                    continue
                key = (int(r["generation"]), int(r["world"]), arm)
                if name == "targets":
                    check(key not in scores, "Duplicate baseline score")
                    scores[key] = tuple(float(r[k]) for k in ("prefix25", "prefix100", "raw_bits", "steps"))
                else:
                    check(key not in traces, "Duplicate baseline trace")
                    traces[key] = r["trace_sha256"]
    expected = {(g, w, a) for g in GENERATIONS for w in HOMES for a in ("home", "retention")}
    expected.update((g, w, a) for g in GENERATIONS for w in WORLDS for a in STAGES)
    check(set(traces) == expected and
          set(scores) == {(g, w, a) for g in GENERATIONS for w in WORLDS for a in BASELINES},
          "Incomplete fusion references")
    return traces, scores


def _weights(session):
    heads = dict(zip(HEADS, session.weights(), strict=True))
    check(all(isinstance(v, bytes) and len(v) == 1156 for v in heads.values()),
          "Invalid coupled weight vector")
    return heads


def _check_score(row, steps, reference):
    check(row["program_bits"] == PROGRAM_BITS and row["steps"] == steps,
          "Incorrect coupled price or physical work")
    check(row["trace_sha256"] == reference and len(bytes.fromhex(row["all_sha256"])) == 32,
          "Original prediction drift or invalid coupled trace")


def _target(seed, g, w, stage, state, data, weights, reference):
    replay = g if stage in ("solo", "solo_local") else 0
    arm = {"pool": "pool", "joint": "joint", "solo": "joint", "solo_local": "local"}[stage]
    with CoupledSession(seed, b"" if replay else state, arm=arm, replay=replay) as fork:
        initial = _weights(fork)
        for name, value in initial.items():
            expected = (bytes(1156) if replay or name.endswith("_reset")
                        else weights[name.removesuffix("_frozen")])
            check(value == expected, f"Wrong inherited weights for {name}")
        row = fork.score(data[:200], w)
        final = _weights(fork)
        check(all(initial[m+"_frozen"] == final[m+"_frozen"] for m in METHODS),
              "Frozen weights changed")
    traces, scores = reference
    _check_score(row, 256*(2304*replay+200), traces[g, w, stage])
    allocated = row["steps"] + (0 if replay else 256*2304*g)
    check(allocated == 256*(2304*g+200), "Unmatched allocation")
    rates = row.pop("rates")
    trace = dict(seed=seed, generation=g, world=w, arm=stage, **row)
    targets = []
    for label, head in READOUTS[stage]:
        cost = rates[head]
        if label in BASELINES:
            check((cost["prefix25"], cost["prefix100"], cost["raw_bits"], allocated)
                  == scores[g, w, label], f"Changed baseline loss for {label}")
        bill = cost["raw_bits"] + PROGRAM_BITS + allocated/65536
        targets.append(dict(seed=seed, generation=g, world=w, arm=label, **cost,
                            steps=allocated, program_bits=PROGRAM_BITS, charged_bits=bill))
    return trace, targets


def _restore(seed, files):
    state, meta = load(path(seed))
    check(meta["seed"] == seed and meta["files"] == files
          and 1 <= len(meta["states"]) == len(meta["rules"]) <= len(GENERATIONS)
          and sha256(state).hexdigest() == meta["states"][-1], "Coupled checkpoint mismatch")
    return state, meta


def run_seed(args):
    seed, files = args
    if path(seed).exists():
        state, meta = _restore(seed, files)
    else:
        state = b""
        meta = dict(seed=seed, files=files, states=[], rules=[], homes=[], retention=[],
                    work=[], traces=[], targets=[])
    streams, reference = inputs(), refs(seed)
    for g in GENERATIONS[len(meta["states"]):]:
        tick, used, steps = time.monotonic(), cpu(), 0
        with CoupledSession(seed, state) as train:
            for w in HOMES:
                row = train.score(streams[w][256*(g-1):256*g], w)
                _check_score(row, 256*256, reference[0][g, w, "home"])
                steps += row["steps"]
                meta["homes"].append(dict(seed=seed, generation=g, world=w, **row))
            weights = _weights(train)
            state = train.snapshot()
        meta["states"].append(sha256(state).hexdigest())
        hashes = {name+"_sha256": sha256(value).hexdigest() for name, value in weights.items()}
        hashes["weights_sha256"] = sha256(b"".join(weights.values())).hexdigest()
        meta["rules"].append(hashes)
        meta["work"].append(receipt(seed, g, "home", tick, used, steps))

        tick, used, steps = time.monotonic(), cpu(), 0
        for w in HOMES:
            with CoupledSession(seed, state) as probe:
                row = probe.score(streams[w][:200], w)
            _check_score(row, 256*200, reference[0][g, w, "retention"])
            steps += row["steps"]
            meta["retention"].append(dict(seed=seed, generation=g, world=w, **row))
        meta["work"].append(receipt(seed, g, "retention", tick, used, steps))

        shift = (seed+g) % len(STAGES)
        for stage in STAGES[shift:] + STAGES[:shift]:
            tick, used, steps = time.monotonic(), cpu(), 0
            for w in WORLDS:
                trace, targets = _target(seed, g, w, stage, state, streams[w], weights, reference)
                steps += trace["steps"]
                meta["traces"].append(trace)
                meta["targets"].extend(targets)
            meta["work"].append(receipt(seed, g, stage, tick, used, steps))
        save(path(seed), state, meta)
        print(f"Seed {seed:02} generation {g} verified", flush=True)
    return seed


def export():
    """Export only complete checkpoints in stable order. No binary state leaves local/."""
    files = protocol()
    tables = {k: [] for k in TABLES}
    for seed in SEEDS:
        _, meta = _restore(seed, files)
        check(len(meta["states"]) == len(GENERATIONS), "Incomplete generation history")
        for g in GENERATIONS:
            tables["states"].append(dict(seed=seed, generation=g, state_sha256=meta["states"][g-1],
                                         **meta["rules"][g-1]))
        for name in ("targets", "traces", "work", "homes", "retention"):
            for row in meta[name]:
                check(row["seed"] == seed, "Seed mismatch")
                if name in ("homes", "retention"):
                    rates = row.pop("rates")
                    row.update({a: rates[a]["raw_bits"] for a in ("joint", *METHODS)})
                tables[name].append(row)
    expected = dict(targets=(WORLDS, ARMS), traces=(WORLDS, STAGES),
                    homes=(HOMES, ("",)), retention=(HOMES, ("",)),
                    work=((0,), ("home", "retention", *STAGES)), states=((0,), ("",)))

    def key(row):
        return row["seed"], row["generation"], row.get("world", 0), row.get("arm", row.get("stage", ""))

    for name, rows in tables.items():
        worlds, labels = expected[name]
        rows.sort(key=key)
        check([key(r) for r in rows] == sorted((s, g, w, a) for s in SEEDS for g in GENERATIONS
                                               for w in worlds for a in labels),
              f"Invalid {name} coverage")
    check(files == protocol(), "Coupled protocol changed")
    DEST.mkdir(parents=True, exist_ok=True)
    for name, rows in tables.items():
        tmp = DEST / f".{name}.csv.tmp"
        with tmp.open("w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)
        tmp.replace(DEST / f"{name}.csv")
    return tables


def timings():
    """One elapsed-time receipt per driver invocation, including orderly interrupts."""
    file = ROOT / "timing.json"
    return json.loads(file.read_text()) if file.exists() else []


def main():
    with lock():
        ROOT.mkdir(parents=True, exist_ok=True)
        files = protocol()
        start, used = time.monotonic(), cpu()
        signal.signal(signal.SIGTERM, interrupt)
        complete = False
        try:
            with multiprocessing.get_context("fork").Pool(4, initializer=worker_start) as pool:
                done = list(pool.imap_unordered(run_seed, [(s, files) for s in SEEDS]))
                pool.close()
                pool.join()
            check(sorted(done) == list(SEEDS) and protocol() == files, "Incomplete or changed run")
            export()
            complete = True
        except KeyboardInterrupt:
            print("Stopped at the last complete checkpoint per seed.", flush=True)
            raise SystemExit(130)
        finally:
            elapsed = time.monotonic()-start
            entry = dict(complete=complete, wall_seconds=elapsed, cpu_seconds=cpu()-used)
            tmp = ROOT / ".timing.tmp"
            tmp.write_text(json.dumps([*timings(), entry], indent=2, allow_nan=False)+"\n")
            tmp.replace(ROOT / "timing.json")
        print(f"All {len(done)} seeds exported in {elapsed:.3f} seconds.", flush=True)


if __name__ == "__main__":
    main()
