"""Disjoint raw rates from frozen support selections. Descriptive only."""
import csv

import numpy as np

from calibration.screen import DEST as SECOND
from calibration.verify import verify as check_second
from hiring.controls import check
from innovation.score import MENUS,group
from innovation.screen import DEST
from innovation.verify import verify

WINDOWS=("1–25","26–100","101–200")


def windows(cumulative):
    check(cumulative.shape==(16,9,3),"Expected the 16 by nine panel and all prefixes")
    return np.diff(cumulative,axis=-1,prepend=0.)/[25,75,100]


def render():
    verify()
    check_second()
    with np.load(DEST/"paths.npz",allow_pickle=False) as archive:
        paths=archive["costs"].reshape(144,2,24,3)
    def rates(name):
        ids=np.array(MENUS[name])
        index=ids[np.argmin(paths[:,0,:,2][:,ids],axis=1)]
        return windows(paths[np.arange(144),1,index].reshape(16,9,3))
    with (SECOND/"visits.csv").open() as f:
        records=list(csv.DictReader(f))
    def calibrated(name):
        return windows(np.array([[float(r[name+"_"+n]) for n in ("25","100","200")]
                                 for r in records]).reshape(16,9,3))
    comparisons=[("Reversible, transferred vs unchanged",rates("identity")-rates("foreign")),
                 ("Reversible, transferred vs local",rates("local")-rates("foreign")),
                 ("Reversible, local vs unchanged",rates("identity")-rates("local")),
                 ("Reversible, expanded vs reference",rates("base")-rates("full")),
                 ("Calibration, expanded vs reference",calibrated("base")-calibrated("full"))]
    lines=["# Disjoint observation windows","","[Post hoc analysis](../WINDOWS.md) on the original support-selected query paths. Positive values are raw bits saved per byte by the first procedure. The two studies have different home fragments and references. The panel intervals describe variation over eight donor panels conditional on these observations. Each omission removes one destination from the aggregate.","",
           "| Comparison | Bytes | Saving | Panel interval | Omission range | Homes improved |",
           "| --- | ---: | ---: | ---: | ---: | ---: |"]
    for name,diff in comparisons:
        for j,period in enumerate(WINDOWS):
            x=diff[:,:,j]
            seed=x.mean(axis=1)
            ci=group(seed.tolist())
            omitted=[np.delete(x,k,axis=1).mean() for k in range(9)]
            wins=int((x.mean(axis=0)>0).sum())
            lines.append(f"| {name} | {period} | {x.mean():+.5f} | "
                         f"[{ci['lower']:+.5f}, {ci['upper']:+.5f}] | "
                         f"[{min(omitted):+.5f}, {max(omitted):+.5f}] | {wins}/9 |")
    return "\n".join(lines)+"\n"


if __name__=="__main__":
    table=render()
    path=DEST/"WINDOWS.md"
    if path.exists():
        check(path.read_text()==table,"Disjoint costs differ")
    else:
        path.write_text(table)
