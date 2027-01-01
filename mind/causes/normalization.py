"""An integer bound on the cost of normalizing the one-byte hindsight envelope."""
import argparse
from fractions import Fraction
from hashlib import sha256
import json
from math import prod
from pathlib import Path
import signal
import time

import numpy as np

from carry.prior import ceil_bits,MARGIN
from causes import screen,timescale
from compare import cpu,digest,lock
from hiring.controls import check
from hiring.run import interrupt
from innovation.report import HOMES
from judge import home
from pooling.tables import _PRICES,_UNIT
from renewal.report import write
from specialize.score import CHARGE

OUTPUT = screen.DEST/"normalization.json"
FILES = ("causes/normalization.py","causes/NORMALIZATION.md","tests/test_causes_normalization.py",
         "causes/results/timescale.json","causes/timescale.py","carry/prior.py")
DEN = 1<<128


def members(y):
    """Advance all counts only after issuing eight simultaneous forecasts."""
    check(y.ndim==1 and len(y)>0 and len(y)%8==0 and np.all((y==0)|(y==1)),"Bits")
    paths = np.empty((len(y),26),dtype=np.int32)
    for i,s in enumerate(range(8,34)):
        latest = [0]*s
        changed = [0]*s
        for k in range(0,len(y),8):
            for t in range(k,k+8):
                g,j = divmod(t,s)
                ones = g-changed[j] if latest[j] else changed[j]
                paths[t,i] = ((2*ones+1)*32768+(g+1)//2)//(g+1)
            for t in range(k,k+8):
                j = t%s
                changed[j] += int(y[t])^latest[j]
                latest[j] = int(y[t])
    return paths


def normalizer(q):
    """Numerator over 65536**8. No floating-point products or bit responses."""
    check(q.ndim==2 and q.shape[0]==8 and q.shape[1]>0 and q.dtype.kind in "iu" and
          np.all((q>=1)&(q<=65535)),"Codes")
    bank = []
    for path in q.T.tolist():
        mass = [1]
        for code in path:
            mass = [p*x for p in mass for x in (65536-code,code)]
        check(sum(mass)==DEN,"Normalization")
        bank.append(mass)
    return sum(map(max,zip(*bank,strict=True)))


def certificate(y,reference):
    q = members(y)
    fees = _PRICES[np.where(y[:,None],q,65536-q)].sum(axis=0,dtype=np.uint64)
    check(np.array_equal(fees,reference),"Price drift")
    numerators = [normalizer(block) for block in q.reshape(-1,8,26)]
    floor = -ceil_bits(DEN**len(numerators),prod(numerators))
    # A 16-bit fractional floor per block supplies a compact public witness.
    # The exact product itself stays private. In a boundary case refine until
    # both the lower and the strict upper bounds certify the exact floor.
    for bits in (16,24,32,64,128):
        low = [(n<<bits)//DEN for n in numerators]
        if validate_interval(low,bits,floor):
            return dict(floor=floor,bits=bits,low=low,
                        digest=sha256(b"".join(n.to_bytes(17,"big") for n in numerators)).hexdigest())
    raise ValueError("Insufficient precision")


def validate_interval(low,bits,floor):
    scale = bits*len(low)
    return (all(1<<bits<=x<=26<<bits for x in low) and
            prod(low)>=1<<(scale+floor) and
            (bits==128 or prod(x+1 for x in low)<=1<<(scale+floor+1)) and
            prod(low)<1<<(scale+floor+1))


def files():
    return {p:digest(Path(p)) for p in FILES}


def run():
    with lock():
        signal.signal(signal.SIGTERM,interrupt)
        start,used = time.monotonic(),cpu()
        check(not OUTPUT.exists(),"Complete normalization receipt")
        pinned = files()
        _,a = home.audit(screen,True)
        timescale.report(json.loads(timescale.OUTPUT.read_text()),a)
        offset = screen.OFFSETS[1]
        rows = [certificate(np.unpackbits(np.frombuffer(s[offset:offset+200],dtype=np.uint8)),
                            a["grid"][w,1,0,6:]) for w,s in enumerate(home.streams())]
        check(files()==pinned,"Source drift")
        d = dict(files=pinned,rows=rows,cpu_s=cpu()-used,elapsed_s=time.monotonic()-start)
        tmp = OUTPUT.with_suffix(".tmp")
        tmp.write_text(json.dumps(d,allow_nan=False)+"\n")
        tmp.replace(OUTPUT)


def report(d,clock,a):
    timescale.report(clock,a)
    check(d["files"]==files() and len(d["rows"])==9,"Receipt")
    c = a["costs"][:,:,1,:,2]
    lines,visits = [],[]
    for w,r in enumerate(d["rows"]):
        f,b,low = r["floor"],r["bits"],r["low"]
        check(0<=f<=1000 and b in (16,24,32,64,128) and len(low)==200 and
              len(bytes.fromhex(r["digest"]))==32 and validate_interval(low,b,f),"Normalizer bound")
        exact = Fraction(clock["rows"][w]["best"][-1],int(_UNIT))
        cap = exact+f-MARGIN
        refs = [Fraction(float(x)) for x in c[:,w,:51].min(axis=1)]
        before = sum(refs)/len(refs)
        visits.append([(Fraction(float(c[i,w,0]))+Fraction(CHARGE),max(ref-exact,0),max(ref-cap,0))
                       for i,ref in enumerate(refs)])
        lines.append(f"| {HOMES[w]} | {float(before/200):.5f} | {float(exact/200):.5f} | "
                     f"{f/200:.5f} | {float(cap/200):.5f} |")
    raw,upper = timescale.ratios(sum(visits,[]))
    omit = [timescale.ratios(sum(visits[:i]+visits[i+1:],[]))[1] for i in range(9)]
    verdict = "below" if upper<2 else "at least"
    return "\n".join(["# What does a valid probability distribution cost?","",
        f"The answer-aware path choice saved **{float(raw):.6f}%**. After normalization, the ideal "
        f"full envelope can save **at most {float(upper):.6f}%**, {verdict} 2% of the original charge. "
        f"The nine single-home omissions give upper bounds from {float(min(omit)):.6f}% to "
        f"{float(max(omit)):.6f}%. All comparisons retain free whole-query fallback and average the same "
        "16 visits to each of nine homes. Each home supplies just one component bank.","",
        "## Lower bounds on cost in bits per byte","",
        "| Home | Best previous | Answer-aware | Minimum normalization cost | Minimum normalized loss |",
        "| --- | ---: | ---: | ---: | ---: |",
        *lines,"","## Why the price of an answer matters","",
        "At a given history let M(x) be the greatest probability assigned to byte x by any of the "
        "608 trajectories. Picking after seeing x uses M(x). Those maxima across possible bytes need "
        "not sum to one. Their sum Z gives a valid conditional forecast M(x)/Z, at an extra cost "
        "of log₂ Z bits for every outcome. This achieves minimax regret on that block. A code guaranteeing "
        "less regret would have to exceed M(x)/Z for every x, impossible for a probability distribution.","",
        "We bounded Z from below by summing maxima over just 26 members. Each is an independent count "
        "of changes at a width of at least eight. A position occurs at most once in the block, so all "
        "eight probabilities are available before the first outcome. We issued them together, verified "
        "each price against the archive and multiplied assigned integer wire codes over every possible byte. "
        "Every member summed exactly to 2¹²⁸ in these units. The observed byte played no role in the sum.","",
        "The table rounds the log of the product of 200 lower normalizers down once per query. "
        "The loss floor deducts 0.001 bit per query for judge error, using the [tariff check](TIMESCALE.md). "
        "The receipt stores lower endpoints in units of 2⁻ᵇ with b given by bits. The upper endpoints "
        "are one unit larger, except at 128 bits where the stored values are exact. Integer products of "
        "both endpoints certify the floor publicly. Verifying the endpoints themselves needs the home data.","",
        f"The calculation took {d['cpu_s']:.2f} CPU and {d['elapsed_s']:.2f} elapsed seconds including "
        "private audit. It used 374,400 wire forecasts and grid prices, 46,800 binary probability trees, "
        "11,980,800 leaf probabilities and 460,800 maxima. No learner was trained. The [registration](../NORMALIZATION.md) "
        "followed the clock results. This bound applies to the ideal normalized envelope. A causal model "
        "that exploits informative history can do better on average by accepting greater worst-case regret. "
        "The calculation gives no general impossibility result for transfer.","",
        "[Certificate](normalization.json) · [Code](../normalization.py) · [Tests](../../tests/test_causes_normalization.py)",""])


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run",action="store_true")
    if parser.parse_args().run:
        run()
    _,data = home.audit(screen)
    write(screen.DEST/"NORMALIZATION.md",
          report(json.loads(OUTPUT.read_text()),json.loads(timescale.OUTPUT.read_text()),data))
    print("Verified normalization certificate")
