"""Audit the published interaction receipts without fitting or opening learner data.

The recorded lower bounds are inputs to this audit. Reconstructing the supporting
planes themselves would require the private designs, coefficients and gradients.
"""
import csv
from fractions import Fraction
from hashlib import sha256
import json
from math import fsum, isclose, isfinite, sqrt
from pathlib import Path
import re


ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "interaction/results"
BINARY = "build/interaction_observer"
STATES = "fusion/results/states.csv"
FILES = {BINARY, STATES, "interaction/SCREEN.md", "interaction/fit.py",
         "interaction/screen.py", "judge/interaction.py", "interaction/observer.c",
         "worlds/manifest.tsv", "interaction/Makefile"}
SEEDS = range(1, 17)
HOMES = range(9)
MODELS = ("additive", "pair", "delayed")
FORWARD = ("free", "ridge")
FITS = [f"{tag}_{model}" for tag in (*FORWARD, "oracle") for model in MODELS]
BITS = 200 * 8
STEPS = BITS * 32
CHARGE = 5504 + Fraction(STEPS, 65536)


def require(ok, message):
    if not ok:
        raise ValueError(message)


def compare(actual, expected, name):
    if isinstance(expected, dict):
        require(isinstance(actual, dict) and actual.keys() == expected.keys(), name)
        for key, value in expected.items():
            compare(actual[key], value, f"{name}.{key}")
    elif isinstance(expected, list):
        require(isinstance(actual, list) and len(actual) == len(expected), name)
        for i, value in enumerate(expected):
            compare(actual[i], value, f"{name}[{i}]")
    elif isinstance(expected, float):
        require(type(actual) in (int, float) and isfinite(actual)
                and isclose(actual, expected, rel_tol=2e-12, abs_tol=1e-10), name)
    else:
        require(type(actual) is type(expected) and actual == expected, name)


def check_sources(summary):
    require(set(summary["files"]) == FILES, "Unexpected source set")
    for name, digest in summary["files"].items():
        require(re.fullmatch("[0-9a-f]{64}", digest), "Invalid source digest")
        path = ROOT / name
        if name == BINARY and not path.exists():
            continue  # Compiled artifacts are absent in a source-only checkout.
        require(sha256(path.read_bytes()).hexdigest() == digest, f"Changed {name}")
    with (ROOT / STATES).open(newline="") as f:
        seeds = [int(r["seed"]) for r in csv.DictReader(f) if r["generation"] == "4"]
    require(sorted(seeds) == list(SEEDS), "Generation four seed mismatch")


def read_rows(digest, limit):
    path = RESULTS / "home.csv"
    raw_csv = path.read_bytes()
    require(sha256(raw_csv).hexdigest() == digest, "Changed home.csv")
    reader = csv.DictReader(raw_csv.decode("utf-8").splitlines())
    fields = {"seed", "world", "support_trace", "query_trace", "support_steps",
              "query_steps", "support_raw", "query_raw"}
    fields.update(f"{name}_{key}" for name in FITS
                  for key in ("value", "lower", "iterations", "calls", "converged"))
    fields.update(f"{tag}_{model}_forward" for tag in FORWARD for model in MODELS)
    require(sorted(reader.fieldnames or []) == sorted(fields), "Invalid visit columns")
    rows = list(reader)
    keys = {(s, w) for s in SEEDS for w in HOMES}
    require(len(rows) == len(keys), "Incomplete visit panel")
    for r in rows:
        for k, v in r.items():
            require(k is not None and v, "Malformed CSV row")
            if k.endswith("_trace"):
                require(re.fullmatch("[0-9a-f]{64}", v), "Invalid packet digest")
            elif k.endswith("_converged"):
                require(v in ("True", "False"), "Invalid solver status")
                r[k] = v == "True"
            elif k in ("seed", "world") or k.endswith(("_steps", "_calls", "_iterations")):
                r[k] = int(v)
            else:
                r[k] = float(v)
                require(isfinite(r[k]) and r[k] >= 0, f"Invalid {k}")
        key = (r["seed"], r["world"])
        require(key in keys, "Unexpected or duplicate seed and home")
        keys.remove(key)
        for tag in ("support", "query"):
            require(r[tag+"_steps"] == 2 * STEPS and 0 < r[tag+"_raw"] <= 16 * BITS,
                    "Bad trajectory charge or loss")
        for name in FITS:
            oracle = name.startswith("oracle_")
            raw = r["query_raw" if oracle else "support_raw"]
            value, lower = r[name+"_value"], r[name+"_lower"]
            # The zero correction and the embedded additive fit are feasible.
            start = raw if name.endswith("additive") else r[name.split("_")[0]+"_additive_value"]
            require(lower <= value + 1e-9 and value <= start + 1e-7, f"Infeasible {name}")
            it = r[name+"_iterations"]
            require(0 <= it <= (limit if oracle else 500) and r[name+"_calls"] > it,
                    f"Bad solver work for {name}")
            if not oracle:
                model = name.split("_")[1]
                require(r["oracle_"+model+"_lower"] <= r[name+"_forward"] + 1e-7,
                        "Query lower bound exceeds a feasible frozen model")
    return rows


def stats(rows):
    def total(key):
        return fsum(r[key] for r in rows)

    raw = total("query_raw")
    paid = raw + float(CHARGE * len(rows))
    a, p, d = (total("oracle_"+m+"_value") for m in MODELS)
    # The larger model contains the additive one. Clamp each lower saving
    # at zero. The upper saving grants the pair every bit of its solver gap.
    low = fsum(max(0., r["oracle_additive_lower"] - r["oracle_pair_value"]) for r in rows)
    high = fsum(r["oracle_additive_value"] - r["oracle_pair_lower"] for r in rows)
    result = dict(raw_bits=raw, paid_bits=paid, additive=a, conditional=p, delayed=d,
                  incremental_pct=100*(a-p)/paid, raw_incremental_pct=100*(a-p)/raw,
                  lower_pct=100*low/paid, upper_pct=100*high/paid,
                  vs_pool_pct=100*(raw-p)/paid, raw_vs_pool_pct=100*(raw-p)/raw,
                  vs_delayed_pct=100*(d-p)/paid)
    for tag in FORWARD:
        a, p, d = (total(f"{tag}_{m}_forward") for m in MODELS)
        for model, value in zip(MODELS, (a, p, d)):
            result[f"{tag}_{model}_bits"] = value
        result[tag+"_incremental_pct"] = 100*(a-p)/paid
        result[tag+"_vs_pool_pct"] = 100*(raw-p)/paid
        result[tag+"_vs_delayed_pct"] = 100*(d-p)/paid
    return result


def interval(values):
    mean = fsum(values) / 16
    error = sqrt(fsum((x-mean)**2 for x in values) / (15 * 16))
    half = 2.131449545559323 * error
    return dict(mean=mean, lower=mean-half, upper=mean+half, pairs=values,
                wins=sum(x > 0 for x in values), ties=values.count(0))


def decision(rows):
    # Compare exact rational representations of the recorded binary64 numbers
    # directly against 1/50, before any rounding to a displayed percentage.
    bill = sum(Fraction(r["query_raw"]) + CHARGE for r in rows)
    low = sum(max(0, Fraction(r["oracle_additive_lower"]) - Fraction(r["oracle_pair_value"]))
              for r in rows)
    high = sum(Fraction(r["oracle_additive_value"]) - Fraction(r["oracle_pair_lower"])
               for r in rows)
    require(0 <= low <= high, "Inconsistent solver bounds")
    if 50 * low >= bill:
        return "implement"
    require(50 * high < bill, "Solver uncertainty crosses the 2% cutoff")
    return "omit"


def verify():
    summary = json.loads((RESULTS / "summary.json").read_text())
    check_sources(summary)
    rounds = summary["rounds"]
    require(1 <= len(rounds) <= 3, "Unexpected refinement count")
    rows = read_rows(summary["home_sha256"], (500, 2500, 10000)[len(rounds)-1])
    pooled = stats(rows)
    homes = {str(w): stats([r for r in rows if r["world"] == w]) for w in HOMES}
    seeds = [stats([r for r in rows if r["seed"] == s]) for s in SEEDS]
    paired = {k: interval([s[k] for s in seeds]) for k in pooled if k.endswith("_pct")}
    calls = {k+"_calls": sum(r[k+"_calls"] for r in rows) for k in FITS}
    failed = {k+"_converged": sum(not r[k+"_converged"] for r in rows) for k in FITS}
    steps = 4 * len(rows) * STEPS
    final = dict(decision=decision(rows), pooled=pooled, steps=steps, evaluations=calls)
    for prior in rounds[:-1]:
        bounds = prior["pooled"]
        require(prior["decision"] == "refine" and bounds["lower_pct"] < 2 <= bounds["upper_pct"],
                "Unjustified extra optimization round")
        compare(prior["steps"], steps, "prior steps")
        for k in pooled:
            if k.startswith(("free_", "ridge_")) or k in ("paid_bits", "raw_bits"):
                compare(bounds[k], pooled[k], "Changed support or base across rounds")
    compare(rounds[-1], final, "last round")
    expected = dict(**final, homes=homes, paired_seed_95=paired, unconverged=failed,
                    extra_cross_bits=16*15*32, total_steps=steps*len(rounds),
                    forward_scores=6*len(rows), trajectories=4*len(rows))
    for key, value in expected.items():
        compare(summary[key], value, key)
    for key in ("cpu_s", "elapsed_s"):
        require(isfinite(summary[key]) and summary[key] > 0, "Invalid timing")
    return summary


if __name__ == "__main__":
    report = verify()
    print(json.dumps(dict(decision=report["decision"], visits=144,
                          binary_checked=(ROOT / BINARY).is_file(),
                          home_sha256=report["home_sha256"], total_steps=report["total_steps"],
                          rounds=len(report["rounds"]), pooled=report["pooled"]),
                     indent=2, allow_nan=False))
