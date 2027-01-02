"""Independent online reconstruction of mixed price paths."""
import numpy as np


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
