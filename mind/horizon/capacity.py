"""Exact wire-price envelopes on the spent query panels."""
from fractions import Fraction
from math import nextafter

import numpy as np

from edits.capacity import HOMES,CHARGE
from hiring.controls import check
from judge.cycle import LOSS

NAMES = ("Whole","16 bits","Per bit","Normalized")
ALLOWANCE = Fraction(1,1_000_000)
# The finest binary64 wire spacing at 512..65024 is 2^-59.
# A single price fits in int64. Use unbounded integers to sum blocks.
SCALE = 1<<59


def prices(codes):
    fee = LOSS[codes]
    values = (fee*SCALE).astype(np.int64)
    check(np.array_equal(values/SCALE,fee),"Wire precision")
    return values


def floor_price(cost):
    return nextafter(float(Fraction(cost,SCALE)-ALLOWANCE),0.0)


def measure(y,paths):
    check(paths.shape==(len(y),135) and len(y)%16==0 and
          np.all((paths>=512)&(paths<=65024)),"Illegal predictive state forecasts")
    paths = paths.astype(np.int64)
    actual = np.where(y[:,None],paths,65536-paths)
    blocks = prices(actual).astype(object).reshape(-1,16,135).sum(axis=1)
    whole = min(sum(map(int,row)) for row in blocks.T)
    blocked = sum(map(int,blocks.min(axis=1)))
    high,low = paths.max(axis=1),65536-paths.min(axis=1)
    oracle = sum(map(int,prices(np.where(y,high,low))))
    q = (65536*high+(high+low)//2)//(high+low)
    norm = sum(map(int,prices(np.where(y,q,65536-q))))
    return np.array([floor_price(x) for x in (whole,blocked,oracle,norm)])


def analyze(bounds,query):
    check(bounds.shape==(9,4) and query.shape==(16,9,325) and np.isfinite(query).all()
          and np.isfinite(bounds).all() and (bounds>0).all() and (bounds<=11200).all()
          and (bounds[:,0]>=bounds[:,1]).all() and (bounds[:,1]>=bounds[:,2]).all()
          and (bounds[:,3]>=bounds[:,2]).all(),"Invalid predictive state bound")
    denominators = [16*CHARGE+sum(map(Fraction,col)) for col in query[:,:,0].T]
    savings = [[sum(max(Fraction(),x-Fraction(b)) for x in map(Fraction,baseline))
                for b in bound] for bound,baseline in zip(bounds,query.min(axis=2).T,strict=True)]
    paid,gains,pct,below = [],[],[],[]
    for omit in (None,*range(9)):
        keep = [j for j in range(9) if j!=omit]
        charge = sum(denominators[j] for j in keep)
        saved = [sum(savings[j][i] for j in keep) for i in range(4)]
        below.append(bool(50*saved[0]<charge))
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
        ("**The full-policy ceiling is below 2%. Omit this family.**" if data["below"] else
         "**The full-policy ceiling is inconclusive.**"),
        "On previously examined queries the judge sees all outcomes and can pick any one of "
        "135 projections fitted without the destination. It takes the cheapest complete trajectory, "
        "including the history of private writes induced by that projection. Only this column and "
        "the [Horizon comparison](RESULTS.md) can rule out this family under the [protocol](../SCREEN.md).","",
        "The second column lets the judge switch between independently maintained experts every "
        "16 bits. The third does so every bit. Each expert retains its own shadow history. "
        "These choices can use the answers. The final column rounds the two outcome maxima back "
        "to one probability distribution. These diagnostics give no learner access to answers.","",
        "## Charged savings with free fallback","",
        "Each visit retains the cheaper of the indicated price and the best complete original "
        "path among 325 options. Each omission removes one destination from scoring. The 16 "
        "seeds repeat the same nine envelopes.","",
        *table(("Omitted","None",*HOMES),data["bounds"],"%"),"",
        "## Price floors in bits per query","",
        *table(("Home",*HOMES),bounds,""),"",
        "The judge adds exact binary64 wire prices as integers in units of 2⁻⁵⁹ bits. It "
        "deducts 0.000001 bits per visit for aggregate pricing error and rounds down. "
        "Private replay verifies the prices with a second summation. The envelope covers "
        "these specific fitted projections on this sample. It does not constrain all "
        "possible representations, training objectives or observations.",""])
