"""Judge-only temporal designs and cross-home system identification."""
import numpy as np


def shifted(data, bitoffset):
    if bitoffset<0 or bitoffset+1600>8*len(data):
        raise ValueError("Expected 1600 bits within this stream")
    byte, phase = divmod(bitoffset, 8)
    bits = np.unpackbits(np.frombuffer(data[byte:byte+200+bool(phase)], dtype=np.uint8))
    return np.packbits(bits[phase:phase+1600]).tobytes()


def delta(x):
    if x.ndim!=3 or x.shape[1:]!=(16,4):
        raise ValueError("Expected paired banks of 8 private voices")
    means = x.reshape(len(x),2,8,4).mean(axis=2).reshape(len(x),8)
    return np.diff(means,axis=0,prepend=np.zeros((1,8)))


def transition(supports,held):
    if len(supports)!=9 or held not in range(9):
        raise ValueError("Expected a single held-out home")
    gram = np.eye(8)
    target = np.zeros((8,8))
    for i,d in enumerate(supports):
        if i==held:
            continue
        gram += d[:-1].T @ d[:-1]
        target += d[:-1].T @ d[1:]
    left,s,right = np.linalg.svd(np.linalg.solve(gram,target).T,full_matrices=False)
    return (left[:,:2]*np.minimum(s[:2],.95)) @ right[:2]


def designs(d,A,seed):
    def add(z):
        return np.column_stack((np.ones(len(d)),z))
    cols = {"constant":np.ones((len(d),1)), "direct":add(d), "spatial":add(d+d@A.T)}
    for lag in (63,64,65):
        z=d.copy()
        z[lag:]+=d[:-lag]@A.T
        cols["lag"+str(lag)]=add(z)
    state, shuffle = d.copy(), d.copy()
    power = np.eye(8)
    for j,lag in enumerate(np.random.default_rng(seed).permutation(np.arange(1,65)),1):
        power = power @ A
        state[j:] += d[:-j] @ power.T
        shuffle[lag:] += d[:-lag] @ power.T
    cols.update(state=add(state),shuffle=add(shuffle))
    return cols
