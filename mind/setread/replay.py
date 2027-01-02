"""Private verification from raw bits, independent example sets and fresh fits.

The caller holds the comparison lock. Nothing here writes a new receipt or
exposes reconstructed binary observations, policies or tick forecasts.
"""
from hashlib import sha256
from math import fsum, prod
import multiprocessing

import numpy as np

from setread import direct
from hiring.controls import check
from hiring.run import worker_start
from interleave.mix import mixture
from judge import extended
from judge.cycle import LOSS
from ridge.direct import posterior


_MASKS = ([1<<i for i in range(8)] +
          [i for i in range(1,256) if i.bit_count()%2==0] + [0])
_KEEP = [_MASKS.index(i) for i in (3,15,63,255,12,48,192)]
_ABLATIONS = ("shuffle","additive","ungated","blind","frozen","short","no_counts")
_PREFIXES = (200,800,1600)


def _tag(value,dtype="<u2"):
    return sha256(value.astype(dtype).tobytes()).hexdigest().encode()


def _tags(q):
    return np.array([_tag(row) for row in q.T],dtype="S64")


def _same(actual,expected,name):
    check(np.array_equal(actual,expected),f"Private replay mismatch in {name}")


def _mix(y,bank):
    return np.stack([mixture(y,np.ascontiguousarray(path))
                     for path in bank.swapaxes(0,1)],axis=1).astype(np.int32)


def _fees(y,q):
    return LOSS[np.where(y[:,None]==0,65536-q,q)]


def _total(rows):
    return np.array([fsum(column) for column in rows.T])


def _prices(y,q):
    fees = _fees(y,q)
    return np.stack([_total(fees[:t]) for t in _PREFIXES],axis=1)


def _accuracy(y,q):
    return np.count_nonzero((q>=32768)==y[:,None],axis=0)


def _historical(job):
    """Rebuild both historical networks and check their full training curves."""
    i,j,y = job
    full,a = direct.fit(y)
    additive,b = direct.fit(y,additive=True)
    weights = np.stack((full,additive))
    _same(weights,_ARCHIVE["training"][i,j],"historical parameters")
    discrepancy = float(np.max(np.abs(np.stack((a,b))-_ARCHIVE["learning"][i,j])))
    check(discrepancy<1e-9,"Different historical loss")
    initial = direct.quantize(direct.initial())
    paths = _mix(y,direct.members(y,np.stack([initial,full,additive])))
    _same(_total(_fees(y,paths)),_ARCHIVE["historical_loss"][i,j],"historical prices")
    _same(_accuracy(y,paths),_ARCHIVE["historical_correct"][i,j],"historical accuracy")
    return weights,discrepancy


def _policies(t,w):
    """Independent construction, with a single rounding for each coordinate."""
    result = []
    for k,masks in enumerate((_MASKS,_MASKS[:8]+[255])):
        for mask in masks:
            rows = ([t[i,j,k] for j in range(8) if mask>>j&1 for i in range(9) if w!=i]
                    if mask else t[w,:,k])
            result.append(np.floor(np.mean(rows,axis=0)+.5))
    return np.asarray(result,dtype=np.int16)


def _envelope(y,q):
    """Cross-check the lower endpoints with direct sums of log prices."""
    outcome = np.where(y[:,None]==1,q,65536-q)
    # Exact products retain the original first-index tie rule on whole paths.
    products = [prod(row.tolist()) for row in outcome.T]
    best,worst = products.index(max(products)),products.index(min(products))
    rows = []
    for part in np.split(outcome,[200,800]):
        maximum,minimum = part.max(axis=1),part.min(axis=1)
        totals = _total(LOSS[part])
        free = fsum(LOSS[maximum])
        excess = fsum(np.log2(1.+(maximum-minimum)/65536.))
        rows.append([totals[best],totals.min(),free,free+excess,excess,
                     totals[worst],totals.max(),np.count_nonzero(maximum-minimum)])
    return np.asarray(rows)


def _paired(y,q,a,w,j):
    """Check both seed copies of each complete panel, including ablations."""
    changed = np.count_nonzero(q!=q[:,7,None],axis=0)
    correct = np.stack([_accuracy(y[:n],q[:n]) for n in _PREFIXES],axis=1)
    expected = dict(changed=changed,correct=correct,hashes=_tags(q),costs=_prices(y,q))
    for key,value in expected.items():
        for seed in (a,a+8):
            stored = _ARCHIVE[key][seed,w,j]
            if key in ("hashes","costs"):
                stored = stored[284:]
            _same(value,stored,key)


def _recipient(job):
    w,j,y,laws = job
    used = laws[:136] if j else laws[[*range(8),135]]
    bank = direct.members(y,used)
    full = _mix(y,bank)
    indices = [*range(8),_KEEP[3]] if j else list(range(8))
    name = "member_tags" if j else "support_member_tags"
    _same(np.stack([_tags(bank[:,k]) for k in indices]),_ARCHIVE[name][w],name)
    count = posterior(y,bank[:,indices],full[:,indices])
    scratch,schedule = direct.scratch(y)
    _same(_tag(schedule,"<i2"),_ARCHIVE["online_tag"][w,j],"online schedule")
    kernel,exact,counts = _mix(y,direct.baselines(y)).T
    initial = direct.members(y,direct.quantize(direct.initial())[None])
    common = np.column_stack((full[:,-1],_mix(y,scratch),kernel,exact,_mix(y,initial),counts))
    changes = []
    for mode in _ABLATIONS:
        if mode=="additive":
            changed = direct.members(y,laws[136:144])
        else:
            changed = direct.members(y,laws[:8],mode=mode)
        changes.append(_mix(y,changed))
    for panel in range(8):
        paths = np.column_stack((common,full[:,panel],*[r[:,panel] for r in changes]))
        _paired(y,paths,panel,w,j)
    if j:
        scramble = direct.members(y,laws[[_KEEP[3]]],mode="shuffle")
        additive = direct.members(y,laws[-1:])
        final = np.column_stack((_mix(y,scramble),_mix(y,additive)))
        _same(_tags(final),_ARCHIVE["final_tags"][w],"last interventions")
        _same(_prices(y,final),_ARCHIVE["final_controls"][w],"last prices")
        _same(_prices(y,full),_ARCHIVE["trace"][w],"acquisition prices")
        _same(_tags(full),_ARCHIVE["tags"][w],"acquisition codes")
        _same(np.count_nonzero(np.diff(full[:,_KEEP[:4]],axis=1),axis=0),
              _ARCHIVE["changes"][w],"chronological revisions")
        check(np.allclose(_envelope(y,full[:,:135]),_ARCHIVE["envelope"][w],
                          atol=1e-9,rtol=0),"Private envelope mismatch")
    return count


def _retention(job):
    w,group,k,y,laws = job
    q = _mix(y,direct.members(y,laws))
    units = np.floor((1<<20)*_fees(y,q)+.5).astype(np.int64)
    _same(units.sum(axis=0),_ARCHIVE["retention"][w,:,group,k],"retention")
    return len(laws)


def _start(a):
    global _ARCHIVE
    worker_start()
    _ARCHIVE = a


def run(a):
    """Verify all new trajectories using only the prescribed home fragments."""
    data,source = extended.verify_inputs((18025,18225))
    check(source["weather"]==[6400,6600,6800],"Wrong weather periods")
    def unpack(buf):
        return np.unpackbits(np.frombuffer(buf,dtype=np.uint8),bitorder="big")
    old = np.stack([unpack(buf[:1024]).reshape(8,1024) for buf in data])
    with multiprocessing.get_context("fork").Pool(4,initializer=_start,initargs=(a,)) as pool:
        fits = pool.map(_historical,[(i,j,y) for i,home in enumerate(old)
                                     for j,y in enumerate(home)],chunksize=1)
        training = np.stack([x for x,_ in fits]).reshape(9,8,2,120)
        recipients,retention = [],[]
        for w,buf in enumerate(data):
            laws = _policies(training,w)
            tags = np.asarray([_tag(row,"<i2") for row in laws[:136]])
            _same(tags,a["policy"][w],"policy digests")
            _same(tags[_KEEP],a["retention_tags"][w],"retention digests")
            for j,offset in enumerate((18025,18225)):
                recipients.append((w,j,unpack(buf[offset:offset+200]),laws))
            donors = np.delete(old,w,axis=0)[:,:2].reshape(16,1024)
            for g,group in enumerate((donors,old[w,:2],old[w,-2:])):
                for k,y in enumerate(group):
                    retention.append((w,g,k,y,laws[_KEEP]))
        checks = sum(pool.map(_recipient,recipients,chunksize=1))
        segments = sum(pool.map(_retention,retention,chunksize=2))
        pool.close()
        pool.join()
    check(checks==244800 and segments==1260 and
          not np.any(a["retention"][:,:,1:,2:]),"Incomplete replay")
    print("Maximum historical loss difference",max(d for _,d in fits))
    print("Verified",2*len(fits),"historical fits,",checks,"posteriors and",segments,
          "retention segments")
