"""Selection and normalization on the registered foreign forecasts only."""
from decimal import Decimal, localcontext
from fractions import Fraction
from math import nextafter, prod

import numpy as np

from hiring.controls import check
from innovation.report import HOMES
from specialize.score import CHARGE

WHOLE, WINDOW, BIT, NORMAL, EXTRA, WORST, HIGH, SPREAD = range(8)
SIZES = np.array([200,600,800])
TOL = 1e-9  # More than covers differences from archived binary64 per-bit logs.


def _price(n,d):
    """Lower binary64 endpoint for log2(n/d) of positive integer products."""
    check(0<d<=n and n.bit_length()<=13601,"Invalid product ratio")
    if n%d==0 and (n//d).bit_count()==1:
        return float((n//d).bit_length()-1)
    with localcontext() as ctx:
        # Each correctly rounded ln has error < 1e-43 on this range at 48
        # digits. Widen generously for subtraction and division by ln(2).
        ctx.prec = 48
        value = (Decimal(n).ln()-Decimal(d).ln())/Decimal(2).ln()-Decimal("1e-36")
        rounded = float(value)
        return nextafter(rounded,0.) if Decimal(rounded)>value else rounded


def measure(y,q):
    """One home's disjoint prices in bits, plus counts of differing codes.

    All 135 maps keep their original histories even when a selector changes
    map. Multiplication over integer wire codes lets the comparison use exact
    likelihoods, including ties. Do not retain individual choices or targets.
    """
    y,q = np.asarray(y),np.asarray(q)
    check(y.shape==(1600,) and y.dtype.kind in "biuf" and ((y==0)|(y==1)).all(),
          "Expected 1600 raw bits")
    check(q.shape==(1600,135) and q.dtype==np.int32 and q.min()>=512 and
          q.max()<=65024 and (q[:2]==32768).all(),"Invalid foreign mixtures")
    paid = np.where(y[:,None],q,65536-q)
    windows = np.split(paid,[200,800])
    products = [[prod(col.tolist()) for col in section.T] for section in windows]
    full = [prod(parts) for parts in zip(*products,strict=True)]
    best = full.index(max(full))
    worst = full.index(min(full))
    out = []
    for section,paths in zip(windows,products,strict=True):
        unit = 1 << (16*len(section))
        # The complementary outcome receives 65536 minus the smallest
        # actual code. Hence the total is invariant to the disclosed bit.
        maximum = section.max(axis=1)
        mass = 65536+maximum-section.min(axis=1)
        actual,total = prod(maximum.tolist()),prod(mass.tolist())
        out.append([_price(unit,paths[best]),_price(unit,max(paths)),_price(unit,actual),
                    _price(total,actual),_price(total,unit),_price(unit,paths[worst]),
                    _price(unit,min(paths)),np.count_nonzero(mass!=65536)])
    return np.asarray(out,dtype=np.float64)


def validate(x,a):
    """Cross-check aggregate extrema and decomposition against public prices."""
    v,trace,costs = x["envelope"],a["trace"],a["costs"]
    check(v.shape==(9,3,8) and v.dtype==np.float64 and np.isfinite(v).all(),
          "Invalid envelope layout")
    check(trace.shape==(9,136,3) and trace.dtype==np.float64 and
          costs.shape==(16,9,2,268,3) and costs.dtype==np.float64 and
          np.isfinite(trace).all() and np.isfinite(costs).all(),"Invalid archive layout")
    foreign = trace[:,:135]
    delta = np.diff(foreign,axis=-1,prepend=0.)
    check((delta>0).all() and (delta<=7*SIZES+TOL).all() and
          (costs[:,:,1,:,2]>0).all(),"Invalid query prices")
    for whole,window,reduce in ((WHOLE,WINDOW,np.min),(WORST,HIGH,np.max)):
        match = (abs(delta-v[:,None,:,whole])<=TOL).all(axis=2).any(axis=1)
        check(match.all() and
              (abs(v[:,:,whole].sum(axis=1)-reduce(foreign[:,:,-1],axis=1))<=TOL).all() and
              (abs(v[:,:,window]-reduce(delta,axis=1))<=TOL).all(),"Foreign price drift")
    free,norm,extra,count = [v[:,:,k] for k in (BIT,NORMAL,EXTRA,SPREAD)]
    check((free>0).all() and (free[:,0]>=2).all() and (free<=v[:,:,WINDOW]+TOL).all()
          and (norm<=7*SIZES+TOL).all() and (extra>=0).all()
          and (abs(norm-free-extra)<=1e-10).all(),"Invalid normalized decomposition")
    # One unit of spread adds log2(1+1/65536) > 1/65536 bits.
    check((count==np.floor(count)).all() and (count>=0).all()
          and (count<=SIZES-[2,0,0]).all() and (extra>=count/65536).all()
          and (extra<=count).all() and ((extra==0)==(count==0)).all(),
          "Inconsistent variation counts")


def savings(x,a):
    """Exact charged upper estimates from conservative window price floors.

    Apply Base once per complete query and seed, never inside a window. The
    fifth value is the advantage of free over normalized after this fallback.
    """
    validate(x,a)
    query = a["costs"][:,:,1,:,2]
    base = query[:,:,:258].min(axis=2)
    paid,gains = [],[]
    for w,v in enumerate(x["envelope"]):
        paid.append(sum(map(Fraction,query[:,w,0].tolist()))+16*Fraction(CHARGE))
        ref = list(map(Fraction,base[:,w].tolist()))
        row = []
        for k in (WHOLE,WINDOW,BIT,NORMAL):
            price = sum(map(Fraction,v[:,k].tolist()))
            row.append(sum(max(0,b-price) for b in ref))
        gains.append(row+[row[2]-row[3]])
    rows = []
    for omit in (None,*range(9)):
        keep = [w for w in range(9) if w!=omit]
        total = sum(paid[w] for w in keep)
        rows.append([100*sum(gains[w][k] for w in keep)/total for k in range(5)])
    return rows


def render(x,a):
    rows = savings(x,a)
    v = x["envelope"]
    out = ["## What can selection among recurrent policies recover?","",
           "The [registered diagnostic](../SCREEN.md) reuses the 135 foreign policies for each "
           "destination, including eight single segments and 127 even subsets. Each policy retains "
           "its own private readouts and width mixture. The judge chooses the best policy over a "
           "whole query, separately over bytes 1–25, 26–100 and 101–200, or after seeing each "
           "bit. All three choices use hindsight. The normalized distribution uses both possible "
           "outcomes before disclosure. Its fallback still uses hindsight.","",
           "Savings use the cheaper of each complete diagnostic trajectory and the best complete "
           "Base trajectory from columns 0–257 per visit. Divide by pooled column-zero query loss "
           f"plus {CHARGE:,} bits per visit. Extra credit is the difference between bit and "
           "normalized savings after that fallback, in percentage points. Omissions exclude "
           "destinations from scoring and keep the donor histories fixed.","",
           "| Omitted | Whole | Three windows | Bit | Normalized | Extra credit |",
           "| --- | ---: | ---: | ---: | ---: | ---: |"]
    for name,row in zip(("None",*HOMES),rows,strict=True):
        out.append(f"| {name} | "+" | ".join(f"{float(n):.6f}%" for n in row[:4])
                   +f" | {float(row[4]):.6f} |")
    out += ["","### What costs disappear with access to answers?","",
            "Let M₀ and M₁ be the largest available codes for zero and one. Their sum T can exceed "
            "65,536. At the observed outcome the free price equals the normalized price "
            "−log₂(M_actual / T) minus the extra log mass log₂(T / 65,536). Only the normalized "
            "term prices a proper distribution. The two terms below precede Base fallback. "
            "Fallback can absorb part or all of the apparent gain.","",
            "Raw costs and extra mass use bits per byte. Whole best and worst keep the same policy "
            "across all three windows. Window best and worst may change at both boundaries. "
            "Spread counts the fraction of bits where the policies disagree on the final code.","",
            "| Destination | Bytes | Whole best | Window best | Bit | Normalized | Extra mass | "
            "Whole worst | Window worst | Spread |",
            "| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"]
    for name,home in zip(("All",*HOMES),(v.mean(axis=0),*v),strict=True):
        for label,size,record in zip(("1–200","1–25","26–100","101–200"),
                                     (1600,*SIZES),(home.sum(axis=0),*home),strict=True):
            cells = [f"{n*8/size:.6f}" for n in record[:SPREAD]]
            out.append(f"| {name} | {label} | "+" | ".join(cells)
                       +f" | {100*record[SPREAD]/size:.3f}% |")
    out += ["","The judge examines 1,944,000 already mixed codes from 1,215 trajectories over "
            "14,400 query positions. Reusing the same forecasts over 16 seeds adds no independent "
            "data. It compares exact integer likelihood products and rounds 48-digit log prices "
            "down to conservative binary64 endpoints. The first four savings columns give upper "
            "estimates before display rounding. Their difference for extra credit is descriptive. "
            "This analysis requires no extra fits or native interactions. The charged comparison "
            "waives policy selection, additional inference and storage.","",
            "The per-bit result bounds selection among these fixed forecasts. It cannot qualify "
            "a learner, show that the choices can be learned in advance or exclude a model that "
            "changes its readout history.",""]
    return "\n".join(out)
