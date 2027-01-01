"""Score whole sequences and audit the proposal space without choosing any policy."""
import csv
import gzip
from hashlib import sha256
import json
from math import fsum, isfinite
import multiprocessing
from pathlib import Path
import signal
import time

from compare import digest, lock
from hiring.controls import check
from hiring.run import interrupt, worker_start, protocol
from hiring.stats import SEEDS, _interval
from judge.fusion_screen import measure

DEST = Path("fusion/results")
GROUPS = ("multi","recent","shuffled","uniform")


def files():
    base = protocol()
    check(base==json.loads(Path("hiring/results/summary.json").read_text())["files"],
          "Changed hiring baseline")
    for name in ("birth/Makefile","fusion/Makefile","fusion/observer.c","fusion/SCREEN.md",
                 "fusion/screen.py","judge/fusion_screen.py","judge/oracle.py",
                 "build/fusion_screen","hiring/results/donors.csv"):
        base[name] = digest(Path(name))
    return base


def novelty(rows, raw):
    """Canonicalize taps within a slot. Compare against all parent banks seen at birth."""
    def canonical(bank):
        return tuple(tuple(sorted(set(bank[i:i+7])-{0})) for i in range(0,64,8))
    by_seed = {}
    result = {name:dict(unique_banks=0,new_conjunctions=0,conjunctions=0) for name in GROUPS}
    check(len(raw)==len(rows)*129*64, "Address count")
    for i,row in enumerate(rows):
        block = raw[i*8256:(i+1)*8256]
        check(sha256(block).hexdigest()==row["address_sha256"],"Address digest")
        parents = by_seed.setdefault(row["seed"],set())
        parents.update(canonical(block[:64]))
        if row["world"]<2:
            continue
        for g,name in enumerate(GROUPS):
            banks = [canonical(block[j*64:(j+1)*64]) for j in range(1+32*g,33+32*g)]
            result[name]["unique_banks"] += len(set(banks))
            for bank in banks:
                for taps in bank[2:]:
                    result[name]["conjunctions"] += 1
                    result[name]["new_conjunctions"] += int(taps not in parents)
    return result


def totals(rows):
    full = fsum(r["full"] for r in rows)
    charged = full + 1536.5*len(rows)
    out = dict(full=full,charged=charged)
    for i,name in enumerate(GROUPS):
        losses = [r["mask_losses"][1+32*i:33+32*i] for r in rows]
        best = fsum(min(r["full"], min(x)) for r,x in zip(rows,losses,strict=True))
        mean = fsum(fsum(x)/32 for x in losses)
        out[name] = dict(best=best,mean=mean,ceiling_pct=100*(full-best)/charged,
                         raw_pct=100*(full-best)/full,mean_pct=100*(full-mean)/charged)
    return out


def summarize(rows,raw):
    check([(r["seed"],r["world"]) for r in rows]==[(s,w) for s in SEEDS for w in range(9)],
          "Missing visit or incorrect order")
    for r in rows:
        m = r["mask_losses"]
        check(len(m)==129 and m[0]==r["full"] and all(0<x<=32768 and isfinite(x) for x in m)
              and (r["world"]>=2 or len(set(m))==1), "Invalid panel")
    t = totals(rows)
    per_seed = [totals(rows[i:i+9]) for i in range(0,144,9)]
    paired = {name:{k:_interval(r[name][k] for r in per_seed) for k in ("ceiling_pct","mean_pct")}
              for name in GROUPS}
    contrasts = {name:{k:_interval(r["multi"][k]-r[name][k] for r in per_seed)
                       for k in ("ceiling_pct","mean_pct")} for name in GROUPS[1:]}
    return dict(overall=t,eligible=t["multi"]["ceiling_pct"]>=2,threshold_pct=2,
                seed_pct=paired,multi_minus_control=contrasts,novelty=novelty(rows,raw),
                by_world=[totals(rows[i::9]) for i in range(9)])


def verify():
    summary = json.loads((DEST/"summary.json").read_text())
    check(summary["files"]==files(),"Source drift")
    for name,h in summary["evidence"].items():
        check(digest(DEST/name)==h,"Evidence drift")
    with (DEST/"home.csv").open() as f:
        rows = [{k:(v if k.endswith("sha256") else json.loads(v)) for k,v in row.items()}
                for row in csv.DictReader(f)]
    raw = gzip.decompress((DEST/"addresses.gz").read_bytes())
    check(all(summary[k]==v for k,v in summarize(rows,raw).items()),"Decision drift")
    return summary


def main():
    with lock():
        signal.signal(signal.SIGTERM,interrupt)
        spec = files()
        t = time.monotonic()
        with multiprocessing.get_context("fork").Pool(4,initializer=worker_start) as pool:
            samples = pool.map(measure,SEEDS)
        rows = [row for records,_,_ in samples for row in records]
        raw = b"".join(chunk for _,_,chunks in samples for chunk in chunks)
        jobs = [item for _,item,_ in samples]
        check(spec==files(),"Changed protocol")
        result = summarize(rows,raw)
        DEST.mkdir(exist_ok=True)
        (DEST/"addresses.gz").write_bytes(gzip.compress(raw,mtime=0))
        with (DEST/"home.csv").open("w",newline="") as f:
            writer = csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator="\n")
            writer.writeheader()
            for row in rows:
                writer.writerow(dict(row,mask_losses=json.dumps(row["mask_losses"],separators=(",",":"))))
        result.update(files=spec,evidence={p:digest(DEST/p) for p in ("home.csv","addresses.gz")},
                      jobs=jobs,steps=sum(j["steps"] for j in jobs),
                      cpu_seconds=fsum(j["cpu_seconds"] for j in jobs),elapsed=time.monotonic()-t)
        (DEST/"summary.json").write_text(json.dumps(result,indent=2,allow_nan=False)+"\n")
        print(verify()["overall"],result["eligible"])


if __name__=="__main__":
    main()
