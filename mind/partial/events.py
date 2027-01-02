"""Label completed words for retrospective attribution after the forecasts are scored."""
import numpy as np

from hiring.controls import check
from judge.cycle import LOSS


def events(y,w):
    """A row records end time, earlier occurrence and proposal before the first bit."""
    seen,history = set(),[]
    mask = (1<<w)-1
    for end in range(w,len(y)+1,w):
        if history:
            last = history[-1]
            recent = history[-129:]
            proposed = {p for u,v in zip(recent[:-1],recent[1:],strict=True)
                        for p in (last^u^v,(last+v-u)&mask)}
        else:
            proposed = set()
        word = sum(int(v)<<j for j,v in enumerate(y[end-w:end][::-1]))
        yield end,int(word in seen),int(word in proposed)
        seen.add(word)
        history.append(word)


def attribution(y,w,bank):
    check(bank.shape==(len(y),13) and bank.dtype.kind in "iu" and
          bank.min()>0 and bank.max()<65536,"Invalid event forecasts")
    price = LOSS[np.where(y[:,None],bank,65536-bank)]
    # Time, previous appearance, proposed, path.
    counts = np.zeros((2,2,2),dtype=np.int64)
    costs = np.zeros((2,2,2,13))
    stop = 0
    for end,old,hit in events(y,w):
        key = int(end>200),old,hit
        counts[key] += 1
        costs[key] += price[stop:end].sum(axis=0)
        stop = end
    tail = price[stop:].sum(axis=0)
    check(np.allclose(costs.sum(axis=(0,1,2))+tail,price.sum(axis=0),rtol=0,atol=1e-8),
          "Tail reconciliation failed")
    return counts,costs,tail
