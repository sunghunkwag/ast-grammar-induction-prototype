"""Exact prefix check for the private mixture of 32 rank representations."""
import numpy as np


def verify(y,members,codes):
    """Count forecasts within one wire unit of the exact uniform Bayesian mean.

    Every numerator uses the member's assigned code for each observed bit.
    Uniform prior and powers of 65,536 cancel. The ratio of successive sums
    of prefix products is the exact assigned code for that tick. Complementing
    the prediction on zero bits leaves the absolute error unchanged.
    """
    y,members,codes = map(np.asarray,(y,members,codes))
    if (y.ndim!=1 or not 1<=len(y)<=1600 or y.dtype.kind not in "biuf"
            or not np.all((y==0)|(y==1))):
        raise ValueError("Expected 1 to 1600 raw bits")
    if (members.ndim!=3 or members.shape[0]!=len(y) or members.shape[2]!=32
            or not members.shape[1] or codes.shape!=members.shape[:2]):
        raise ValueError("Expected tick by fit by 32 members and one code per tick and fit")
    for values in (members,codes):
        if values.dtype.kind not in "iu" or not np.all((values>=1)&(values<=65535)):
            raise ValueError("Expected integer wire codes from 1 to 65535")

    bits = y.tolist()
    for fit in range(members.shape[1]):
        mass = [1]*32
        total = 32
        rows = members[:,fit].tolist()
        mixed = codes[:,fit].tolist()
        for tick,(bit,row,p) in enumerate(zip(bits,rows,mixed,strict=True)):
            if not bit:
                row = [65536-v for v in row]
                p = 65536-p
            mass = [x*v for x,v in zip(mass,row,strict=True)]
            after = sum(mass)
            if abs(after-p*total)>total:
                raise ValueError(f"Posterior tolerance exceeded at tick {tick}, fit {fit}")
            total = after
    return len(y)*members.shape[1]
