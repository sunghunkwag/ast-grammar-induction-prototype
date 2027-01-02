"""Quantization sensitivity of the fixed-copula ceiling on the same home queries."""
import argparse
from contextlib import nullcontext
from decimal import Decimal, ROUND_FLOOR, localcontext
from fractions import Fraction
import json
from math import prod
from pathlib import Path
import signal
import time

import numpy as np

from compare import cpu, digest, lock
from copula import bound, diagnostic, replay, screen
from hiring.controls import check
from hiring.run import interrupt
from influence.screen import checkpoint
from innovation.report import HOMES
from innovation.screen import arrays_digest, sha
from judge import extended, home
from renewal.report import write
from specialize.score import CHARGE

ROOT = screen.ROOT / "wire"
RECEIPT = screen.DEST / "wire.json"
FILES = ("copula/WIRE.md", "copula/diagnostic.py", "copula/wire.py", "copula/posterior.py",
         "tests/test_copula_wire.py", "tests/test_copula_posterior.py", "influence/screen.py",
         "copula/results/diagnostic.json", "copula/results/diagnostic.npz",
         "judge/referee.py", "interleave/mix.py", "renewal/report.py")
Q = bound.Q
MICRO = bound.MICRO


def relaxed(h, d, point):
    """Lower bound -sum log2(P + 1/65536) at a certified ideal witness."""
    check((point > 0).all() and (point.sum(axis=0) == Q).all() and
          (point.sum(axis=1) == Q).all() and (d % 256 == 0).all() and
          (d < 1 << 27).all(), "Invalid tangent data")
    # A doubly stochastic table has total mass 8. Increase each coefficient
    # by D/(8*65536), clearing all denominators with a factor of 2048.
    shifted = h * 2048 + (d // 256)[:, None, None]
    rows = shifted.reshape(len(h), 64)
    x = rows @ point.ravel()
    check((x > 0).all() and (x < (1 << 62)).all(), "Mass overflow")
    # Use arbitrary-precision integers for every upward-rounded derivative.
    gradient = [0] * 64
    for row, den in zip(rows.tolist(), x.tolist(), strict=True):
        for k, value in enumerate(row):
            gradient[k] += (value * Q * Q + den - 1) // den
    gap = bound.assignment(np.array(gradient, dtype=object).reshape(8,8)) - len(h) * Q
    check(gap >= 0, "Negative tangent gap")
    with localcontext() as ctx:
        ctx.prec = 48
        top = Decimal(prod(d.tolist()) * (2048 * Q)**len(h)).ln().next_minus()
        bottom = Decimal(prod(x.tolist())).ln().next_plus()
        log_two = Decimal(2).ln().next_plus()
        ctx.rounding = ROUND_FLOOR
        nats = max(Decimal(0), top - bottom - Decimal(gap) / Q)
        return int((nats * MICRO / log_two).to_integral_value()), gap


def wire_floor(microbits):
    # 1,600 log2(1+2^-16) < 0.037 twice, then 0.001 for the tariff.
    return max(0, (int(microbits) - 37000) * 15 // 16 - 38000)


def calculate(w, buf, a, x):
    from copula import posterior
    offset = screen.OFFSETS[1]
    y = screen.bits(buf[offset:offset+200])
    ref = diagnostic.expected(a,w)
    r = replay.replay(y, ref["tables"])
    check(np.array_equal([sha(col,"<u2").encode() for col in r["codes"].T], ref["tags"]),
          "Changed query paths")
    calls = posterior.verify(y, r["members"], r["codes"])
    check(calls == 14400, "Incomplete posterior replay")
    results = []
    for k, (prev, obs) in enumerate(r["groups"]):
        h,d = bound.factors(prev,obs,2+k//2)
        point = bound.witness(h)
        check(arrays_digest([prev,obs,point]).encode() == x["proof"][w,k],
              "Witness or group drift")
        results.append(relaxed(h,d,point))
    return dict(tangents=np.array(results,dtype=np.int64), count=np.array([calls],dtype=np.int64))


def pin():
    return {p:digest(Path(p)) for p in FILES}


def produce(a, x, pinned, private):
    data,_ = extended.verify_inputs(screen.OFFSETS)
    version = home.version(pinned)
    cells, reused = [], []
    for w,buf in enumerate(data):
        path = ROOT/f"{w:02}.npz"
        if path.exists():
            reused.append(w)
        def build():
            return calculate(w,buf,a,x)
        row = checkpoint(path,[version,w],None if private else build)
        if private:
            fresh = build()
            check(set(row)==set(fresh) and all(np.array_equal(row[k],fresh[k]) for k in row),
                  "Rounding proof drift")
        with np.load(path, allow_pickle=False) as f:
            receipt = json.loads(f["info"].item())
        cells.append(dict(**receipt, **{k:v.tolist() for k,v in row.items()}))
    return cells,reused


def validate(doc, a, x):
    check(doc["files"] == pin() and len(doc["cells"]) == 9 and
          all(0 < doc[k] < float("inf") for k in ("elapsed_s","cpu_s")) and
          doc["reused"] == sorted(set(doc["reused"]) & set(range(9))), "Changed receipt")
    version = home.version(doc["files"])
    losses = []
    for w,cell in enumerate(doc["cells"]):
        table = np.asarray(cell["tangents"])
        check(table.shape == (32,2) and table.dtype == np.int64 and
              (table >= 0).all() and np.all(table[:,0] <= x["floor"][w,:,1]) and
              cell["key"] == [version,w] and cell["count"] == [14400] and
              0 < cell["cpu_s"] < float("inf") and
              arrays_digest([table,np.array(cell["count"])]) == cell["sha256"], "Invalid cell")
        loss = wire_floor(table[:,0].min())
        check(loss <= MICRO*a["trace"][w,diagnostic.FITS,2].min(), "Actual path beats ceiling")
        losses.append(loss)
    return losses


def percentages(a, losses):
    rows = []
    for w,loss in enumerate(losses):
        paths = a["costs"][:,w,1,:,2]
        saved = sum(max(0, Fraction(float(v)) - Fraction(loss,MICRO)) for v in paths[:,:151].min(axis=1))
        paid = sum(Fraction(float(v)) + Fraction(CHARGE) for v in paths[:,0])
        rows.append((saved,paid))
    def ratio(group):
        saved,paid = map(sum,zip(*group,strict=True))
        return 100*saved/paid
    return ratio(rows), [ratio(rows[:w]+rows[w+1:]) for w in range(9)]


def render(doc, a, x):
    losses = validate(doc,a,x)
    value, omissions = percentages(a,losses)
    lines = ["# Could probability rounding change the conclusion?", "",
             f"The conditional ceiling is **{float(value):.6f}%** of the original charge. "
             f"With one destination omitted the highest ceiling is {float(max(omissions)):.6f}%. "
             "This [follow-up](../WIRE.md) uses the same queries and prices as the "
             "[ideal analysis](DIAGNOSTIC.md). It cannot change the decision.", "",
             "Allow different fixed positive doubly stochastic tables and initial weights on "
             "each query. Retain the original private counts, rank bins and forecast clock. "
             "Allow one unit of error on the 65,536 grid for each member probability and one "
             "unit from the exact Bayesian mixture of these rounded members. The latter "
             "condition was checked by integer prefix products on all 129,600 archived mixture "
             "decisions across eight historical fits and the full fit in each home. For "
             "hypothetical tables the conclusion requires these same error limits.", "",
             "| Home | Ideal floor, bits | Conservative wire floor, bits | Cap without home |",
             "| --- | ---: | ---: | ---: |"]
    for w,name in enumerate(HOMES):
        lines.append(f"| {name} | {x['floor'][w,:,0].min()/MICRO:.6f} | "
                     f"{losses[w]/MICRO:.6f} | {float(omissions[w]):.6f}% |")
    lines += ["","## Derivation","",
              "Write δ = 1/65,536. For two probabilities a and b, (ab + δ)(1 + δ) exceeds "
              "(a + δ)(b + δ) by δ(1 − a)(1 − b). Induction gives the group allowance "
              "(P + δ)(1 + δ)^(k−1) for k bits of joint ideal probability P. The final "
              "partial group obeys the same inequality. Adding δ to P adds δ/8 to each "
              "normalized coefficient because the table entries sum to eight. Reuse the "
              "[ideal witnesses](DIAGNOSTIC.md) with these shifted coefficients, rounding "
              "the gradients upward by exact integer division. The tangent inequality "
              "still holds. Any negative relaxed floor yields zero when applying "
              "it to a proper probability path.", "",
              "The ideal Bayesian likelihood of the rounded paths is their weighted average, "
              "bounded by its largest member. For its conditional probability x in [δ,1], "
              "x + δ ≤ (1 + δ) x^(15/16). Take logarithms and use convexity of "
              "log(exp(t) + δ) in t between log δ and zero. The proposed line bounds "
              "both endpoints. Each factor (1 + δ) over 1,600 bits costs less than "
              "0.037 bits. Subtract 0.037 from the best relaxed floor, multiply by 15/16, "
              "subtract another 0.037 and allow 0.001 bit for tariff arithmetic. Round the "
              "result down to microbits and allow free fallback on each visit.", "",
              f"[Production](wire.json) used {doc['cpu_s']:.2f} CPU seconds and "
              f"{doc['elapsed_s']:.2f} elapsed seconds, including a replay of all 81 mixtures, "
              "288 tangent calculations and the public input audit. The second private check "
              "repeats the calculation independently of the cached cells.", ""]
    return "\n".join(lines)


def main(args):
    with lock() if args.run or args.private else nullcontext():
        signal.signal(signal.SIGTERM,interrupt)
        start,used = time.monotonic(),cpu()
        pinned = pin()
        _,a,x = diagnostic.audit()
        if args.run:
            check(not RECEIPT.exists(),"Completed rounding study")
            ROOT.mkdir(exist_ok=True)
            cells,reused = produce(a,x,pinned,False)
            doc = dict(files=pinned,cells=cells,reused=reused,elapsed_s=time.monotonic()-start,
                       cpu_s=cpu()-used+sum(cells[i]["cpu_s"] for i in reused))
            validate(doc,a,x)
            tmp = RECEIPT.with_suffix(".tmp")
            tmp.write_text(json.dumps(doc,indent=2,allow_nan=False)+"\n")
            tmp.replace(RECEIPT)
        else:
            doc = json.loads(RECEIPT.read_text())
            validate(doc,a,x)
            if args.private:
                check(produce(a,x,pinned,True)[0] == doc["cells"], "Private receipt drift")
            report = render(doc,a,x)
            write(screen.DEST/"WIRE.md",report)
            print(report.splitlines()[2])


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    flags = cli.add_mutually_exclusive_group()
    flags.add_argument("--run",action="store_true")
    flags.add_argument("--private",action="store_true")
    main(cli.parse_args())
