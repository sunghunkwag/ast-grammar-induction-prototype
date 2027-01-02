"""Exact wire-price envelopes on the spent query panels."""
from fractions import Fraction
from math import nextafter

import numpy as np

from edits.capacity import HOMES,CHARGE
from hiring.controls import check
from judge.cycle import LOSS

NAMES = ("Whole","16 bits","Per bit","Normalized")
ALLOWANCE = Fraction(1,1_000_000)
# At these codes LOSS lies in [log2(8/7), 3]. The finest binary64 step
# is 2^-55, so sixteen prices fit in int64 but whole sums need Python ints.
SCALE = 1<<55


def prices(codes):
    fee = LOSS[codes]
    values = (fee*SCALE).astype(np.int64)
    check(np.array_equal(values/SCALE,fee),"Wire precision")
    return values


def floor_price(cost):
    return nextafter(float(Fraction(cost,SCALE)-ALLOWANCE),0.0)


def measure(y,paths):
    check(paths.shape==(len(y),135) and len(y)%16==0 and
          np.all((paths>=8192)&(paths<=57344)),"Illegal alignment forecasts")
    actual = np.where(y[:,None],paths,65536-paths)
    blocks = prices(actual).reshape(-1,16,135).sum(axis=1)
    whole = min(sum(map(int,row)) for row in blocks.T)
    blocked = sum(map(int,blocks.min(axis=1)))
    high,low = paths.max(axis=1),65536-paths.min(axis=1)
    oracle = sum(map(int,prices(np.where(y,high,low))))
    q = (65536*high+(high+low)//2)//(high+low)
    norm = sum(map(int,prices(np.where(y,q,65536-q))))
    return np.array([floor_price(x) for x in (whole,blocked,oracle,norm)])


def analyze(bounds,query):
    check(bounds.shape==(9,4) and query.shape==(16,9,312) and np.isfinite(query).all()
          and np.isfinite(bounds).all() and (bounds>0).all() and (bounds<=4800).all()
          and (bounds[:,0]>=bounds[:,1]).all() and (bounds[:,1]>=bounds[:,2]).all()
          and (bounds[:,3]>=bounds[:,2]).all(),"Invalid alignment bound")
    denominators = [16*CHARGE+sum(map(Fraction,col)) for col in query[:,:,0].T]
    savings = [[sum(max(Fraction(),x-Fraction(b)) for x in map(Fraction,baseline))
                for b in bound] for bound,baseline in zip(bounds,query.min(axis=2).T,strict=True)]
    paid,gains,pct,below = [],[],[],[]
    for omit in (None,*range(9)):
        keep = [j for j in range(9) if j!=omit]
        charge = sum(denominators[j] for j in keep)
        saved = [sum(savings[j][i] for j in keep) for i in range(4)]
        below.append(bool(50*saved[1]<charge))
        pct.append([float(100*s/charge) for s in saved])
        paid.append(float(charge))
        gains.append(list(map(float,saved)))
    return dict(names=list(NAMES),below=below[0],all_omissions_below=all(below[1:]),
                bounds=pct,paid_bits=paid,gain_bits=gains)


def render(bounds,query):
    data = analyze(bounds,query)
    def table(labels,values,unit):
        return ["| "+labels[0]+" | "+" | ".join(NAMES)+" |","|---|"+"---:|"*4,
                *["| "+s+" | "+" | ".join(f"{x:.8f}"+unit for x in row)+" |"
                  for s,row in zip(labels[1:],values,strict=True)]]
    return "\n".join(["# How much could perfect selection recover?","",
        ("**The block ceiling is below 2%. Omit this family.**" if data["below"] else
         "**The block ceiling is inconclusive.**"),
        "The external judge can see every answer in nine previously scored queries. It can choose "
        "among all 135 historical foreign policies anew for each 16-bit block. Every policy "
        "starts the block from the same private history. No fitted rule carries posterior mass "
        "from the preceding block. This gives a valid optimistic bound for the registered fits "
        "even if a chooser could anticipate future shifts.","",
        "The first column restricts the judge to one policy per query. The third gives a fresh "
        "choice on every bit, granting the two outcomes separate maxima. These probabilities can "
        "sum to more than one. The fourth divides each maximum by their sum and rounds once on "
        "the wire. It is a separate diagnostic. Only the block ceiling and the [Align comparison]"
        "(RESULTS.md) can rule the study out under the [registration](../SCREEN.md).","",
        "## Charged savings with free fallback","",
        "Each visit retains the cheaper of the indicated price and the best complete original "
        "path among 312 options. Each omission removes one destination from scoring. The 16 "
        "seeds repeat the same nine envelopes.","",
        *table(("Omitted","None",*HOMES),data["bounds"],"%"),"",
        "## Price floors in bits per query","",
        *table(("Home",*HOMES),bounds,""),"",
        "The judge adds exact binary64 wire prices as integers in units of 2⁻⁵⁵ bits. It "
        "deducts 0.000001 bits per visit for aggregate pricing error and rounds down. "
        "Private replay verifies the prices with a second summation. The envelope covers "
        "these fitted policies and reset rules on this sample. It does not constrain all "
        "possible alignments, training objectives or observations.",""])
