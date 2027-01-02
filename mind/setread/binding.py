"""Cross interventions on retrieved examples with interventions on width evidence."""
import argparse
import json
from pathlib import Path
import re
import signal
import time

import numpy as np

from compare import cpu,digest,lock
from hiring.controls import check
from hiring.run import interrupt
from judge import extended,home,setread
from judge.cycle import LOSS
from renewal.report import write
from setread import screen
from setread.binding_check import check_cross

DEST = screen.DEST
OUT = DEST/"binding.json"
FILES = ("setread/BINDING.md","setread/SCREEN.md","setread/binding.py","setread/binding_check.py",
         "setread/screen.py","setread/direct.py","judge/setread.py","judge/home.py",
         "judge/cycle.py","judge/extended.py","renewal/report.py","compare.py",
         "tests/test_setread_binding.py","tests/test_setread_binding_check.py",
         "setread/results/paths.npz","setread/results/summary.json")
COLUMNS = (291,292,294)
LABELS = ("Set","Shuffle","Ungated","Both")
EFFECTS = ("Binding with gate","Binding without gate","Gate with binding","Interaction")
WINDOWS = ("1–25","26–100","101–200","1–200")
SOURCES = ("Diagonal","Fixed history","Reallocation")


def banks(y,laws):
    altered = laws.copy()
    altered[:,-8:] = 0
    packed = np.concatenate((laws,altered))
    original,shuffle = (setread.members(y,packed,mode) for mode in ("standard","shuffle"))
    return np.stack((original[:,:8],shuffle[:,:8],original[:,8:],shuffle[:,8:]),axis=2)


def cross(y,b):
    """Use row forecasts but score column members to determine the next weights."""
    check(y.ndim==1 and 1<=len(y)<=1600 and ((y==0)|(y==1)).all() and
          b.shape==(len(y),8,4,16) and b.dtype==np.int32 and
          b.min()>=512 and b.max()<=65024,"Invalid banks")
    history = np.zeros(b.shape,dtype=np.float64)
    past = np.where(y[:-1,None,None,None],b[:-1],65536-b[:-1])
    history[1:] = np.cumsum(LOSS[past],axis=0)
    log_mass = -4.-history
    mass = np.exp2(log_mass-log_mass.max(axis=-1,keepdims=True))
    numer = (b[:,:,:,None,:]*mass[:,:,None,:,:]).sum(axis=-1)
    return np.floor(.5+numer/mass.sum(axis=-1)[:,:,None,:]).astype(np.int32)


def one(y,laws):
    b = banks(y,laws)
    q = cross(y,b)
    check(check_cross(y,laws,b,q)==q.size,"Incomplete cross check")
    flat = q.reshape(len(y),-1)
    return dict(costs=home.price(y,flat).reshape(8,4,4,3),tags=screen.tags(flat).reshape(8,4,4))


def verify_cells(c,h,primary):
    check(c.shape==(9,8,4,4,3) and h.shape==c.shape[:-1] and h.dtype==np.dtype('S64')
          and np.isfinite(c).all() and all(re.fullmatch(rb"[0-9a-f]{64}",x) for x in h.flat),
          "Invalid factorial inventory")
    delta = np.diff(c,axis=-1,prepend=0.)
    check(np.all((delta>0)&(delta<=[1400,4200,5600])),"Invalid factorial price")
    for i,k in enumerate(COLUMNS):
        check(np.array_equal(h[:,:,i,i].T,primary["hashes"][:8,:,1,k]) and
              np.array_equal(c[:,:,i,i].transpose(1,0,2),primary["costs"][:8,:,1,k]),
              "Changed diagonal")
    for w in range(9):
        seen = {}
        for tag,row in zip(h[w].flat,c[w].reshape(-1,3),strict=True):
            check(np.array_equal(seen.setdefault(tag,row),row),"Changed duplicate")


def contrast(costs):
    a,b,c,d = np.moveaxis(costs,-1,0)
    return np.stack([b-a,d-c,c-a,(b-a)-(d-c)],axis=-1)


def effects(c):
    """Inputs are cumulative. Analyze disjoint windows and the whole trajectory."""
    rates = np.concatenate((np.diff(c,axis=-1,prepend=0.)/[25,75,100],c[...,-1:]/200),axis=-1)
    diag = contrast(np.diagonal(rates,axis1=2,axis2=3))
    fixed = contrast(rates[:,:,:,0].swapaxes(-1,-2))
    return np.stack([diag,fixed,diag-fixed])


def stats(x):
    homes,panels = x.mean(axis=1),x.mean(axis=0)
    m = x.mean()
    def band(a,t):
        width = t*a.std(ddof=1)/np.sqrt(len(a))
        return [m-width,m+width]
    omit = np.array([np.delete(homes,w).mean() for w in range(9)])
    return dict(mean=m,homes=band(homes,2.306004135204166),
                panels=band(panels,2.3646242515927844),omission=[omit.min(),omit.max()],
                positive=int((homes>0).sum()))


def analyze(c):
    values = effects(c)
    result = {}
    failures = []
    for i,source in enumerate(SOURCES):
        result[source] = {}
        for j,window in enumerate(WINDOWS):
            table = {}
            for k,name in enumerate(EFFECTS):
                s = stats(values[i,:,:,j,k])
                table[name] = s
                if i<2 and j in (0,2) and k!=1 and min(s["mean"],s["omission"][0])<=0:
                    failures.append([source,window,name])
            result[source][window] = table
    return dict(effects=result,failed=failures,supported=not failures)


def files():
    return {k:digest(Path(k)) for k in FILES}


def load(pins):
    src = json.loads((DEST/"summary.json").read_text())
    check(src["evidence"]["paths.npz"]==pins["setread/results/paths.npz"] and
          all(src["files"][k]==pins[k] for k in pins if k in src["files"]),"Primary evidence mismatch")
    with np.load(DEST/"paths.npz",allow_pickle=False) as a:
        return {k:a[k] for k in ("costs","hashes","training")}


def run():
    with lock():
        signal.signal(signal.SIGTERM,interrupt)
        check(not OUT.exists(),"Factorial analysis already completed")
        start,used = time.monotonic(),cpu()
        pins = files()
        a = load(pins)
        data,_ = extended.verify_inputs(screen.OFFSETS)
        result = []
        for w,buf in enumerate(data):
            y = screen.bits(buf[18225:18425])
            laws = screen.all_fits(a["training"],w)[:8]
            key = [home.version(pins),w,screen.sha(y,"u1"),screen.sha(laws,"<i2")]
            row = screen.checkpoint(screen.ROOT/f"binding-{w:02}.npz",key,lambda:one(y,laws))
            result.append(row)
        cells = home.stack(result)
        c,h = cells["costs"],cells["tags"]
        verify_cells(c,h,a)
        doc = dict(files=pins,costs=c.tolist(),tags=h.astype(str).tolist(),analysis=analyze(c),
                   exact_checks=9*8*16*1600,member_codes_per_engine=9*8*4*16*1600,
                   cpu_s=cpu()-used,elapsed_s=time.monotonic()-start)
        check(files()==pins,"Inputs changed")
        tmp = OUT.with_suffix(".tmp")
        tmp.write_text(json.dumps(doc,allow_nan=False,separators=(",",":"))+"\n")
        tmp.replace(OUT)
        return doc


def verify():
    doc = json.loads(OUT.read_text())
    pins = files()
    check(pins==doc["files"] and doc["exact_checks"]==1843200 and
          doc["member_codes_per_engine"]==7372800 and
          all(0<doc[k]<np.inf for k in ("cpu_s","elapsed_s")),"Binding receipt mismatch")
    c = np.array(doc["costs"])
    h = np.array(doc["tags"])
    check(h.dtype==np.dtype("U64"),"Malformed digest")
    verify_cells(c,h.astype("S64"),load(pins))
    check(analyze(c)==doc["analysis"],"Changed factorial effects")
    return doc


def render(doc):
    d = doc["analysis"]
    verdict = "Passed" if d["supported"] else "Missed"
    out = ["# Does the gate make better use of bound examples?","",
           f"**{verdict} the [registered diagnostic](../BINDING.md).** "
           f"{len(d['failed'])} of 12 required comparisons failed the strict sign or omission test. "
           "The four paths use the same private counts, historical fits and observations. Shuffle "
           "rotates earlier outcomes. Ungated removes the nonlinear interaction with the match "
           "distribution. The final path combines these changes.","",
           "## Whole-query loss","",
           "Bits per byte, averaged across nine destinations and eight panels. Rows supply the "
           "current width predictions. Columns supply the history of earlier width losses.","",
           "| Forecasts / history | Set | Shuffle | Ungated | Both |","| --- | ---: | ---: | ---: | ---: |"]
    rates = np.mean(np.array(doc["costs"])[...,-1],axis=(0,1))/200
    for name,row in zip(LABELS,rates,strict=True):
        out.append(f"| {name} | "+" | ".join(f"{x:.7f}" for x in row)+" |")
    out += ["","## Effects","",
            "A positive binding benefit means correct past context and outcome pairs reduce cost. "
            "A positive interaction means that benefit is larger with the gate active. Diagonal uses "
            "each path’s own history. Fixed history uses Set’s earlier losses for all rows. Reallocation "
            "is their difference, which depends on the choice of reference. All values use raw bits per "
            "byte. Intervals are descriptive 95% Student intervals. Omissions keep donor fits fixed. "
            "The sign test includes every omission. A cross marks a failed requirement.",""]
    for source,groups in d["effects"].items():
        out += ["### "+source,"","| Bytes | Effect | Mean | Home interval | Panel interval | Omission range | Positive homes |",
                "| --- | --- | ---: | ---: | ---: | ---: | ---: |"]
        for window,rows in groups.items():
            for name,s in rows.items():
                marker = " ×" if [source,window,name] in d["failed"] else ""
                bands = " | ".join(f"[{s[k][0]:+.7f}, {s[k][1]:+.7f}]" for k in ("homes","panels","omission"))
                out.append(f"| {window} | {name}{marker} | {s['mean']:+.7f} | {bands} | {s['positive']}/9 |")
        out.append("")
    out += ["## Checks and scope","",
            "Two independent engines compared 7,372,800 member codes each. Integer likelihood products "
            "checked 1,843,200 crossed mixtures within one code. The three overlapping diagonal paths "
            "matched the primary digests and prices. The [receipt](binding.json) retains cumulative prices "
            "and digests by destination, panel, row and column. "
            f"Private verification and calculation took {doc['cpu_s']:.3f} CPU seconds and "
            f"{doc['elapsed_s']:.3f} elapsed seconds. No new fits, data or native steps were used. "
            "Seed repetitions, shared observations and multiple comparisons limit inference. "
            "This test cannot change the primary decision or certify independent transfer.",""]
    return "\n".join(out)


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run",action="store_true")
    doc = run() if parser.parse_args().run else verify()
    write(DEST/"BINDING.md",render(doc))
    print("Binding hypothesis supported",doc["analysis"]["supported"])
