"""Independent eight-outcome probe. A row contributes only on its eighth disclosure."""
from collections import deque
from io import BytesIO

import numpy as np

from horizon.direct import addresses


_WIDTH = np.arange(2,18)
_BASE = np.cumsum(_WIDTH)-_WIDTH
_SIZE = int(_WIDTH.sum())
_START = 33
_DELAY = 8


def _position(t):
    return _BASE+t%_WIDTH


def _wire(a,b):
    return np.clip(((a<<16)+b//2)//b,512,65024).astype(np.int32)


class _Private:
    """One query. Each queued instance binds a past key to its partial outcome row."""

    def __init__(self,maps):
        self.maps = maps
        self.t = 0
        self.history = np.zeros(_START,dtype=np.uint8)
        self.total = np.zeros((_SIZE,9),np.int64)
        self.count = np.zeros((_SIZE*16*len(maps),9),np.int64)
        self.queue = deque()

    def issue(self):
        # At this point the next bit has never been supplied. Its placeholder
        # is excluded by the strict histories used in direct.addresses.
        last = addresses(np.append(self.history,np.uint8(0)),self.maps)[-1]
        row = _position(self.t)
        keys = (np.arange(len(self.maps))[:,None]*_SIZE+row)*16+last
        base = self.total[row]
        n,s = base[:,:1],base[:,1:]
        local = self.count[keys]
        visits,hits = local[:,:,:1],local[:,:,1:]
        p = _wire(hits*(n+1)+2*s+1,(visits+2)*(n+1))
        raw = _wire(2*s+1,2*(n+1))
        self.queue.append((self.t,keys,np.zeros((16,8),np.uint8)))
        return np.concatenate((p,raw[None]),axis=0)

    def reveal(self,bit):
        delta = self.history[-_WIDTH]^bit
        for tick,_,targets in self.queue:
            targets[:,self.t-tick] = delta
        if self.queue and self.t-self.queue[0][0]==_DELAY-1:
            tick,keys,targets = self.queue.popleft()
            row = _position(tick)
            self.total[row,0] += 1
            self.total[row,1:] += targets
            self.count[keys,0] += 1
            self.count[keys,1:] += targets
        self.history[:-1] = self.history[1:]
        self.history[-1] = bit
        self.t += 1

    def save(self):
        """Serialize bounded private state and the already closed part of each pending row."""
        buf = BytesIO()
        np.savez(buf,t=self.t,history=self.history,total=self.total,count=self.count,
                 times=np.array([tick for tick,_,_ in self.queue],dtype=np.int64),
                 keys=np.array([key for _,key,_ in self.queue],dtype=np.int64),
                 targets=np.array([a for _,_,a in self.queue],dtype=np.uint8))
        return buf.getvalue()

    @classmethod
    def restore(cls,maps,snapshot):
        state = cls(maps)
        with np.load(BytesIO(snapshot),allow_pickle=False) as saved:
            state.t = int(saved["t"].item())
            state.history = saved["history"]
            state.total = saved["total"]
            state.count = saved["count"]
            state.queue = deque(zip(saved["times"].tolist(),saved["keys"],saved["targets"],strict=True))
        return state


def forecast(y,maps,wake=None):
    """Score ticks 33 through len(y)-8. Append Position after all projection paths."""
    y,maps = np.asarray(y),np.asarray(maps)
    if (y.ndim!=1 or not 40<=len(y)<=1600 or y.dtype.kind not in "biu"
            or not ((y==0)|(y==1)).all()):
        raise ValueError("Expected a bounded bit sequence")
    if (maps.ndim!=3 or not 1<=len(maps)<=136 or maps.shape[1:]!=(16,16)
            or maps.dtype.kind not in "iu" or (maps>4096).any() or (maps< -4096).any()):
        raise ValueError("Invalid projection list")
    if wake is not None and (not isinstance(wake,(int,np.integer)) or not 0<wake<len(y)):
        raise ValueError("Invalid wake boundary")
    out = np.empty((len(y)-40,len(maps)+1,16,8),np.int32)
    state = _Private(maps)
    for t in range(len(y)):
        if t==wake:
            saved = state.save()
            del state
            state = _Private.restore(maps,saved)
        if _START<=t<=len(y)-_DELAY:
            out[t-_START] = state.issue()
        state.reveal(int(y[t]))
    if state.queue or state.total[:,0].sum()!=16*len(out):
        raise ArithmeticError("Unclosed probe windows")
    return out
