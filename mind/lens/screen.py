"""Home-only registered decision. Choices never leave the scorer."""
import csv
import json
import multiprocessing
import signal
import time
from math import fsum
from pathlib import Path

from compare import digest, lock
from hiring.controls import check
from hiring.run import interrupt, worker_start
from hiring.stats import SEEDS, _interval
from judge.lens_screen import measure
from trust.run import protocol

DEST = Path("lens/results")
PRICE = 3456 + 65536 / 65536
KEYS = ("transfer", "joint", "best_bit", "best_byte", "best_block", "best_world")


def files():
    base = protocol()
    check(base == json.loads(Path("trust/results/summary.json").read_text())["files"],
          "Changed baseline")
    for p in ("build/lens_screen", "lens/observer.c", "lens/observer_main.c",
              "judge/lens_screen.py", "lens/SCREEN.md", "lens/screen.py",
              "trust/results/donors.csv", "trust/results/states.csv"):
        base[p] = digest(Path(p))
    return base


def totals(rows):
    sums = {k: fsum(row[k] for row in rows) for k in KEYS}
    charge = PRICE * len(rows)
    joint = sums["joint"]
    return dict(raw_bits=sums, tariff=charge,
                savings_pct={k: 100*(joint-sums[k])/(joint+charge) for k in KEYS[2:]},
                raw_pct=100*(joint-sums["best_bit"])/joint,
                versus_A_pct=100*(sums["transfer"]-sums["best_bit"])/(sums["transfer"]+charge))


def summarize(rows):
    check(len(rows)==144 and {(r["seed"], r["world"]) for r in rows}==
          {(s,w) for s in SEEDS for w in range(9)}, "Missing home visit")
    for r in rows:
        check(0 < r["best_bit"] <= r["best_byte"] <= r["best_block"] <= r["best_world"]
              <= r["transfer"]+1e-8, "Mask inconsistency")
    overall = totals(rows)
    return dict(overall=overall, eligible=overall["savings_pct"]["best_bit"] >= 2,
                threshold_pct=2, seed_pct=_interval(
                    totals([r for r in rows if r["seed"]==s])["savings_pct"]["best_bit"]
                    for s in SEEDS),
                by_world=[totals([r for r in rows if r["world"]==w]) for w in range(9)])


def main():
    with lock():
        signal.signal(signal.SIGTERM, interrupt)
        spec = files()
        t = time.monotonic()
        with multiprocessing.get_context("fork").Pool(4,initializer=worker_start) as pool:
            samples = pool.map(measure, SEEDS)
        rows = [r for records,_ in samples for r in records]
        work = [job for _,job in samples]
        check(all(job["steps"]==9*65536 for job in work) and files()==spec, "Run drift")
        result = summarize(rows)
        DEST.mkdir(exist_ok=True)
        out = DEST/"home.csv"
        with out.open("w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)
        result.update(files=spec, home_sha256=digest(out), jobs=work, steps=144*65536,
                      tick_count=144*2048, mask_readouts=144*2048*256,
                      cpu_seconds=fsum(w["cpu_seconds"] for w in work),
                      elapsed=time.monotonic()-t)
        (DEST/"screen.json").write_text(json.dumps(result,indent=2,allow_nan=False)+"\n")
        print(result["overall"], result["seed_pct"], result["eligible"])


if __name__ == "__main__":
    main()
