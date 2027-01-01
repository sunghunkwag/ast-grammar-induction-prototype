"""Independent chronological audit of the three central standalone forecasts."""
from hashlib import sha256
import json
from pathlib import Path
import signal
import time

import numpy as np

from compare import cpu, digest, lock
from cursor.screen import DEST
from cursor.verify import verify
from hiring.controls import check
from hiring.run import interrupt
from predictive.screen import streams

RECEIPT = DEST/"replay.json"


def trace(data, priors=None):
    # Search the actual prefix as bytes of zeros and ones. A match ending at
    # position j-1 offers bit j, which must already be present.
    seen = bytearray()
    lags = []
    hits, trials = [0]*96,[0]*96
    paths = [[bytearray() for _ in range(3)] for _ in range(8)]
    searches = 0
    for octet in data:
        for shift in range(7,-1,-1):
            t = len(seen)
            if t:
                length = min(64,t-1)
                while length:
                    searches += 1
                    pos = seen.rfind(seen[t-length:],0,t-1)
                    if pos>=0:
                        break
                    length -= 1
                j = pos+length if length else t-1
                lags.append((t-j,int(length>=4)+int(length>=8)+int(length>=16)))
            offers = []
            for i,age in enumerate((0,1,2,4,8,16,32,64)):
                if age>=t:
                    break
                lag,bucket = lags[t-age-1]
                wrong = sum(seen[k]!=seen[k-lag] for k in range(t-min(8,age),t))
                cell = 12*i+3*bucket+min(2,wrong)
                offers.append((cell,seen[t-lag]))
            if priors is not None:
                for panel,prior in enumerate(priors):
                    private,adapt,restart = (.5,1),(.5,1),(.5,1)
                    for i,(cell,symbol) in enumerate(offers):
                        a = (hits[cell]+4)/(trials[cell]+8)
                        b = (hits[cell]+32*prior[cell])/(trials[cell]+32)
                        if a>private[0]:
                            private = a,symbol
                        if b>adapt[0]:
                            adapt = b,symbol
                        if i==0:
                            restart = adapt
                    for output,(p,symbol) in zip(paths[panel],(private,adapt,restart),strict=True):
                        code = int(65536*(p if symbol else 1-p)+.5)
                        output.extend(min(65535,max(1,code)).to_bytes(2,"little"))
            # The current bit is disclosed here, after all settings emit.
            y = (octet >> shift)&1
            seen.append(y)
            for cell,symbol in offers:
                hits[cell] += int(y==symbol)
                trials[cell] += 1
    if priors is None:
        return (hits,trials),searches
    return np.array([[sha256(buf).hexdigest() for buf in panel] for panel in paths],dtype="S64"),searches


def replay():
    data = streams()
    searches = 0
    counts = np.empty((9,8,2,96),dtype=np.int64)
    for w,home in enumerate(data):
        for i in range(8):
            counts[w,i],n = trace(home[128*i:128*i+128])
            searches += n
    with np.load(DEST/"paths.npz",allow_pickle=False) as f:
        rates,hashes = f["rates"],f["hashes"]
    for w,home in enumerate(data):
        panels = counts.sum(axis=0)-counts[w]
        priors = [(a+4)/(b+8) for a,b in panels]
        sha = [sha256(p.astype("<f8").tobytes()).hexdigest().encode() for p in priors]
        check(np.array_equal(rates[:,w,0],sha*2),"Transferred rates differ")
        for phase,offset in enumerate((6425,6625)):
            h,n = trace(home[offset:offset+200],[p.tolist() for p in priors])
            searches += n
            expected = hashes[:,w,phase][:,[21,35,56]]
            check(np.array_equal(np.tile(h,(2,1)),expected),"Prequential forecast mismatch")
    return searches


def main():
    with lock():
        signal.signal(signal.SIGTERM,interrupt)
        t,used = time.monotonic(),cpu()
        verify()
        files = {str(f):digest(f) for f in (Path("cursor/replay.py"),DEST/"summary.json",DEST/"paths.npz")}
        if RECEIPT.exists():
            doc = json.loads(RECEIPT.read_text())
            check(doc["files"]==files and doc["checked_paths"]==864 and doc["checked_rates"]==144,
                  "Changed replay receipt")
            print("Chronological audit receipt verified")
            return
        searches = replay()
        doc = dict(files=files,checked_paths=864,checked_rates=144,searches=searches,
                   training_bits=72*1024,recipient_bits=18*1600,solo_predictions=18*8*3*1600,
                   cpu_s=cpu()-used,elapsed_s=time.monotonic()-t)
        tmp = RECEIPT.with_suffix(".tmp")
        tmp.write_text(json.dumps(doc,indent=2)+"\n")
        tmp.replace(RECEIPT)
        print("Independent chronological audit passed",doc["checked_paths"],"paths")


if __name__=="__main__":
    main()
