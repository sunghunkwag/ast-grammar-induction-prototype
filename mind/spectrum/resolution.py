"""Recover the influence of width using only published likelihood floors."""
from fractions import Fraction
from time import monotonic,process_time

import numpy as np

from hiring.controls import check
from innovation.report import HOMES
from renewal.report import write
from specialize.score import CHARGE
from spectrum import analysis,diagnostic


def rows(a,x):
    b = x["bounds"]
    q = a["costs"][:,:,1,:,2]
    best = q[:,:,:183].min(axis=2)
    raw = sum(Fraction(float(v)) for v in best.flat)
    paid = sum(Fraction(float(v))+Fraction(CHARGE) for v in q[:,:,0].flat)
    def summarize(bounds):
        # [seeds, homes, relaxation, rounding]
        z = np.zeros((3,2),dtype=object)
        for panel,w in np.ndindex(16,9):
            base = Fraction(float(best[panel,w]))
            for k,j in np.ndindex(3,2):
                floor = Fraction(int(bounds[panel,w,k,j]),1_000_000)
                z[k,j] += max(0,base-floor)
        return np.array(100*z/paid,dtype=float),float(100*z[0,0]/raw)
    def common(floor):
        return np.broadcast_to(floor,(16,9,3,2))
    support = b[np.arange(9)[None,:],x["widths"].T[np.arange(16)%8]-2]
    data = [("Best separately",*summarize(common(b.min(axis=1)))),
            ("Chosen on support",*summarize(support))]
    check(np.array_equal(data[0][1],analysis.caps(a,x)[0]),"Different free-width bound")
    for k in range(16):
        data.append((str(k+2),*summarize(common(b[:,k]))))
    check(all((r[1]<=data[0][1]).all() for r in data),"A restricted width improved the ceiling")
    return data


def render(a,x):
    data = rows(a,x)
    best = x["bounds"][:,:,0,0].argmin(axis=1)+2
    out = ["# How much does knowing the next count reveal?", "",
           f"The two-bit width alone gives an ideal count ceiling of {data[2][1][0,0]:.6f}% "
           f"of the charge, equivalent to {data[2][2]:.3f}% of Base prediction cost. "
           f"It has the lowest count floor in {int((best==2).sum())} of nine destinations. "
           f"Using the earlier support widths gives {data[1][1][0,0]:.6f}% of the charge.","",
           "This is a post hoc summary of the [capacity evidence](CAPACITY.md). When the four "
           "two-bit words have different previous counts, knowing the count identifies the "
           "entire next word. A large answer-conditioned ceiling does not say how accurately "
           "a causal system can anticipate the answer. Even at a width chosen before the "
           "query, the calculation still discloses the count and grants free fallback.","",
           "The first row lets every query choose a width separately for each relaxation. "
           "The next uses the historical Spectrum fit's width chosen on support per panel. "
           "The remaining rows impose one common width. All columns except the last divide "
           "by the original charged denominator. The last divides the same ideal count "
           "savings by Base prediction cost with program and step charges excluded. "
           "These are upper bounds on savings, in percent.","",
           "| Width | Count ideal | Count wire | Status ideal | Status wire | Fixed ideal | Fixed wire | Count ideal / Base |",
           "| --- |"+" ---: |"*7]
    for name,values,fraction in data:
        out.append(f"| {name} | "+" | ".join(f"{v:.6f}" for v in (*values.flat,fraction))+" |")
    out += ["","## Ideal floors with count access","",
            "Each loss is in bits for one 200-byte query. Break tied minima by the smaller width.","",
            "| Destination | Best width | Best floor | Width 2 | Width 8 | Width 16 |",
            "| --- | ---: | ---: | ---: | ---: | ---: |"]
    for name,k,row in zip(HOMES,best,x["bounds"],strict=True):
        out.append(f"| {name} | {k} | "+" | ".join(f"{row[j-2,0,0]/1e6:.6f}" for j in (k,2,8,16))+" |")
    out += ["","The analysis reuses the published microbit bounds with no new fits or "
            "predictions. [Code](../resolution.py) · [Cost and reproduction](../REPRODUCE.md)",""]
    return "\n".join(out)


if __name__=="__main__":
    start,used = monotonic(),process_time()
    _,a,x = diagnostic.audit()
    doc = render(a,x)
    write(diagnostic.DEST/"RESOLUTION.md",doc)
    print(doc.splitlines()[2])
    print("Process and elapsed seconds",process_time()-used,monotonic()-start)
