"""Independent online reconstruction of mixed price paths."""
import numpy as np

from hiring.controls import check
from judge.referee import _LOSS


def posterior(y,codes,at=None):
    weights = [1]*codes.shape[1]
    predictions = []
    for tick,(bit,values) in enumerate(zip(y.tolist(),codes.tolist(),strict=True)):
        if tick==at:
            # Each observed wire probability contributes at most 16 bits.
            data = b"".join(v.to_bytes(2*tick+1,"little") for v in weights)
            size = 2*tick+1
            weights = [int.from_bytes(data[i:i+size],"little") for i in range(0,len(data),size)]
        one = [z*x for z,x in zip(values,weights,strict=True)]
        p,r = divmod(sum(one),sum(weights))
        predictions.append(p+int(r*2>=sum(weights)))
        weights = one if bit else [(x<<16)-v for x,v in zip(weights,one,strict=True)]
    return np.array(predictions,np.int32)


def replay(y,bank):
    result = np.empty((len(y),3),np.int32)
    for j,length in enumerate((8,12,16)):
        totals = [0]*36
        for start in range(0,len(y),length):
            chosen = min(range(36),key=totals.__getitem__)
            end = start+length
            result[start:end,j] = bank[start:end,j,chosen]
            if end<=len(y):
                for b,values in zip(y[start:end].tolist(),bank[start:end,j].tolist(),strict=True):
                    for k,z in enumerate(values):
                        totals[k] += int(_LOSS[z if b else 65536-z]*(1<<20)+0.5)
    return result


def check_uniform(y,paths,q):
    """Check the error relative to the unrounded exact posterior."""
    weights = [1]*paths.shape[1]
    for b,row,x in zip(y.tolist(),paths.tolist(),q.tolist(),strict=True):
        denom = sum(weights)
        one = [v*w for v,w in zip(row,weights,strict=True)]
        check(abs(x*denom-sum(one))<=denom,"Uniform precision loss")
        weights = one if b else [(w<<16)-v for w,v in zip(weights,one,strict=True)]
