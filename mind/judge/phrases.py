"""External chronological dictionary and suffix forecasts on one private fragment."""
import numpy as np


def _suffixes(bits):
    """Pre-disclosure counts at each available unpadded depth, plus four controls."""
    records = {}
    padded = [{} for _ in (2,5,8)]
    forecasts, visits, ones = [], [], []
    history = 0
    for t in range(len(bits)):
        # Each leading 1 below distinguishes a suffix from a longer zero extension.
        keys = [(1<<d) | (history & ((1<<d)-1)) for d in range(min(t,24)+1)]
        n, r = [], []
        for k in keys:
            total, count = records.get(k,(0,0))
            n.append(total)
            r.append(count)
        visits.append(n)
        ones.append(r)
        p = (r[0]+.5)/(n[0]+1)
        for d in range(1,len(keys)):
            p = (r[d]+2*p)/(n[d]+2)
        short = [history & m for m in (3,31,255)]
        row = []
        for table,k in zip(padded,short):
            total,count = table.get(k,(0,0))
            row.append((count+.5)/(total+1))
        forecasts.append((*row,p))

        bit = bits[t]
        for d,k in enumerate(keys):
            records[k] = (n[d]+1,r[d]+bit)
        for table,k in zip(padded,short):
            total,count = table.get(k,(0,0))
            table[k] = (total+1,count+bit)
        history = ((history<<1) | bit) & ((1<<24)-1)
    return np.asarray(forecasts), visits, ones


def _parse(bits,mask,visits,ones):
    # Empty strings have sentinel 1. U has at most 11 data bits and V at most 12.
    dictionary,used = set(),set()
    prefix,pair = {},{}
    u = v = 1
    active = completed = longest = aligned = 0
    primary,partial,shadow = [],[],[]
    for t in range(len(bits)):
        if u!=1:
            used.add(u)
            active += 1
        key = (v<<12) | u
        n,r = prefix.get(u,(0,0))
        m,s = pair.get(key,(0,0))
        p0 = (r+.5)/(n+1)
        p1 = (s+2*p0)/(m+2)
        primary.append(p1)
        partial.append(p0)

        # The raw data preceding the tick end in V then U. Read all-position
        # counts for these suffixes, even if their earlier boundaries differed.
        d = u.bit_length()-1
        h = d+v.bit_length()-1
        counts,positives = visits[t],ones[t]
        backoff = (positives[d]+.5)/(counts[d]+1)
        shadow.append((positives[h]+2*backoff)/(counts[h]+2))

        bit = bits[t]
        prefix[u] = n+1,r+bit
        pair[key] = m+1,s+bit
        extension = (u<<1) | bit
        if extension in dictionary:
            u = extension
            continue
        length = d+1
        if length<12 and len(dictionary)<128:
            # Count this extension under the same U across all previous V.
            occurrence = (r if bit else n-r)+1
            group = 0 if occurrence==1 else 1 if occurrence<4 else 2
            cell = 2*group + (abs(p1-p0)>=.125)
            if mask & (1<<cell):
                dictionary.add(extension)
        v,u = extension,1
        completed += 1
        longest = max(longest,length)
        aligned += (t+1)%8==0
    return primary,partial,shadow,(len(dictionary),len(used),active,completed,longest,aligned)


def bank(y):
    """Return p1, p0, all-position shadow, suffix forecasts and parser totals.

    Each of the first three arrays has one column per admission mask. Suffix
    columns are the padded depths 2, 5, 8 and the unpadded interpolated rate.
    The six totals per mask count admissions, reused entries, nonempty ticks,
    completed phrases, longest completion and completions at a multiple of 8.
    """
    y = np.asarray(y)
    if (y.ndim!=1 or not 1<=len(y)<=1600 or y.dtype.kind not in "biuf"
            or not np.all((y==0)|(y==1))):
        raise ValueError("Expected 1 to 1600 binary observations")
    bits = y.astype(np.int64).tolist()
    suffix,visits,ones = _suffixes(bits)
    p1,p0,shadow = (np.empty((len(bits),64)) for _ in range(3))
    stats = np.empty((64,6),dtype=np.int64)
    for mask in range(64):
        p1[:,mask],p0[:,mask],shadow[:,mask],stats[mask] = _parse(bits,mask,visits,ones)
    return p1,p0,shadow,suffix,stats
