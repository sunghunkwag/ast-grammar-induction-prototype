"""Chronological one-bit state programs for wordwise differences."""
from operator import index

import numpy as np


# Adjacent bits in the truth table differ only in the incoming state.
MEMORYLESS = tuple(j for j in range(256) if ((j^(j>>1)) & 0x55)==0)
SUB = sum(1 << (4*x+2*y+b) for x in (0,1) for y in (0,1) for b in (0,1) if y<x+b)
ADD = sum(1 << (4*x+2*y+b) for x in (0,1) for y in (0,1) for b in (0,1) if x+y+b>=2)
_PROGRAMS = np.arange(256,dtype=np.uint8)


def paths(y,width,displaced=False):
    """Return a 16-bit wire code per tick and program, in program order.

    A fixed position is processed across words in parallel. Each incoming
    state depends only on earlier positions in the same word. Counts run
    exclusively over earlier words, even for an incomplete final word.
    """
    y = np.asarray(y)
    if (y.ndim!=1 or not 1<=len(y)<=1600 or y.dtype.kind not in "biuf"
            or not np.all((y==0)|(y==1))):
        raise ValueError("Expected 1 to 1600 binary observations")
    w = index(width)
    if not 2<=w<=33:
        raise ValueError("Expected a width from 2 through 33")
    y = y.astype(np.uint8,copy=False)
    n = len(y)
    x = np.zeros(n,dtype=np.uint8)
    if displaced:
        j = np.arange(max(0,n-w))
        x[w:] = y[w*(j//w)+(j+1)%w]
    else:
        x[w:] = y[:-w]

    q = np.empty((n,256),dtype=np.uint16)
    visits = np.arange((n+w-1)//w,dtype=np.int32)[:,None]
    state = np.zeros((len(visits),256),dtype=np.uint8)
    for pos in range(min(w,n)):
        actual = y[pos::w,None]
        previous = x[pos::w,None]
        state = state[:len(actual)]
        count = visits[:len(actual)]
        invert = state^previous
        transformed = actual^invert
        ones = np.empty_like(state,dtype=np.int32)
        ones[0] = 0
        np.cumsum(transformed[:-1],axis=0,dtype=np.int32,out=ones[1:])
        # Invert the probability before exact nearest-code rounding.
        raw = np.where(invert,count-ones,ones)
        denominator = count+1
        code = ((2*raw+1)*32768+denominator//2)//denominator
        q[pos::w] = np.clip(code,1,65535)
        state = (_PROGRAMS >> (4*previous+2*actual+state)) & 1
    return q
