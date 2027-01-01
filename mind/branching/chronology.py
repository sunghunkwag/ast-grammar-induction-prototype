"""Independent one-tick replay of archived lag programs, without search.

The program is fixed before replay. This checks disclosure order for the
private counts conditional on that program. It cannot establish whether its
structure was selected causally. The archive includes hindsight programs.
"""
from hashlib import sha256
import json
from math import fsum, isfinite, log2
from pathlib import Path
import signal
import time

import numpy as np

from compare import cpu, digest, lock
from hiring.controls import check
from hiring.run import interrupt
from predictive.screen import streams


DEST = Path("branching/results")
RECEIPT = DEST/"chronology.json"
FILES = (Path("branching/chronology.py"), Path("worlds/manifest.tsv"),
         DEST/"summary.json", DEST/"paths.npz")


def trace(fragment,program):
    """Use only heap addresses and a growing bytearray of past binary outcomes."""
    check(len(fragment)==200 and len(program)==15 and max(program)<=16, "Invalid replay input")
    past = bytearray(16)
    counts,ones = [0]*31,[0]*31
    codes = bytearray()
    losses = []
    lookups = 0
    for octet in fragment:
        for shift in range(7,-1,-1):
            node = 0
            while node<15 and program[node]:
                node = 2*node+1+past[-program[node]]
                lookups += 1
            # The posterior numerator and denominator are both doubled.
            numerator = 65536*(2*ones[node]+1)
            denominator = 2*(counts[node]+1)
            q,r = divmod(numerator,denominator)
            q = min(65535,max(1,q+int(2*r>=denominator)))
            codes.extend(q.to_bytes(2,"little"))

            bit = (octet >> shift) & 1
            losses.append(16-log2(q if bit else 65536-q))
            past.append(bit)
            counts[node] += 1
            ones[node] += bit
    prices = tuple(fsum(losses[:n]) for n in (200,800,1600))
    occupancy = (sum(n>0 for n in counts),max(counts))
    return sha256(codes).hexdigest().encode(), prices, occupancy, bytes(codes), lookups


def inventory(a):
    unique = 0
    for w in range(9):
        for phase in (0,1):
            programs = {v.tobytes() for v in a["programs"][:,w,phase].reshape(-1,15)}
            if phase:
                programs.update(v.tobytes() for v in a["grown_programs"][w])
            unique += len(programs)
    regular = 16*9*2*15
    growing = 9*4
    return dict(checked_paths=regular+growing, checked_prefixes=3*(regular+growing),
                checked_occupancies=regular, checked_growing=growing,
                unique_paths=unique, predictions=unique*1600, history_comparisons=9*3*1600)


def replay(a):
    data = streams()
    lookups = 0
    for w in range(9):
        for phase,offset in enumerate((7225,7425)):
            fragment = data[w][offset:offset+200]
            cache = {}

            def compare_one(tree,h,c,occupancy=None):
                nonlocal lookups
                key = tree.tobytes()
                if key not in cache:
                    cache[key] = trace(fragment,key)
                    lookups += cache[key][-1]
                observed,prices,visits,codes,_ = cache[key]
                check(h==observed, "Chronological wire digest mismatch")
                check(tuple(c)==prices, "Chronological prefix loss mismatch")
                if occupancy is not None:
                    check(tuple(occupancy)==visits, "Leaf occupancy mismatch")
                return codes

            for seed in range(16):
                k = seed,w,phase
                for i,tree in enumerate(a["programs"][k]):
                    compare_one(tree,a["hashes"][k][7+i],a["costs"][k][7+i],
                                a["occupancy"][k][i])
            if phase:
                previous = None
                for g,tree in enumerate(a["grown_programs"][w]):
                    codes = compare_one(tree,a["grown_hashes"][w,g],a["grown"][w,g])
                    if previous is not None:
                        changed = sum(codes[j:j+2]!=previous[j:j+2] for j in range(0,3200,2))
                        check(changed==a["changes"][w,g-1], "Growing path changes differ")
                    previous = codes
    return lookups


def main():
    with lock():
        signal.signal(signal.SIGTERM,interrupt)
        t,used = time.monotonic(),cpu()
        files = {str(p):digest(p) for p in FILES}
        screen = json.loads((DEST/"summary.json").read_text())
        check(screen["evidence"]["paths.npz"]==files[str(DEST/"paths.npz")] and
              screen["files"]["worlds/manifest.tsv"]==files["worlds/manifest.tsv"],
              "Evidence or input manifest differs from screen")
        with np.load(DEST/"paths.npz",allow_pickle=False) as f:
            a = dict(f)
        work = inventory(a)
        if RECEIPT.exists():
            doc = json.loads(RECEIPT.read_text())
            check(doc["files"]==files and all(doc[k]==v for k,v in work.items())
                  and 0<doc["lag_lookups"]<=4*work["predictions"]
                  and all(isfinite(doc[k]) and doc[k]>0 for k in ("cpu_s","elapsed_s")),
                  "Changed chronological audit receipt")
            print("Chronological audit receipt verified")
            return
        lookups = replay(a)
        check(files=={str(p):digest(p) for p in FILES}, "Audit inputs changed")
        doc = dict(files=files,**work,lag_lookups=lookups,cpu_s=cpu()-used,elapsed_s=time.monotonic()-t)
        tmp = RECEIPT.with_suffix(".tmp")
        tmp.write_text(json.dumps(doc,indent=2,allow_nan=False)+"\n")
        tmp.replace(RECEIPT)
        print("Independent heap replay passed",doc["checked_paths"],"paths")


if __name__=="__main__":
    main()
