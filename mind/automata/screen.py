"""External empirical Bayes opportunity measurement on recurrent private keys."""
import multiprocessing
from pathlib import Path
import sys

import numpy as np

from automata.prior import fit as learn, permute, diagnostic
from automata.score import LABELS,summarize
from hiring.controls import check
from hiring.run import worker_start
from innovation.screen import sha
from judge import home
from judge.automata import data,predict,REDUCED
from judge.pooling import wire

ROOT = Path("local/automata")
DEST = Path("automata/results")
FILES = ("automata/SCREEN.md","automata/screen.py","automata/score.py","automata/prior.py",
         "judge/automata.py","judge/pooling.py","tests/test_automata_events.py",
         "tests/test_automata_prior.py","tests/test_automata_score.py","tests/test_automata_screen.py")
FIELDS = ("costs","hashes","states","priors","bounds","first")
OFFSETS = (8025,8225)
DEPTHS = (2,5,8)
UNIFORM = np.full(513,1/513)
FITS = ("foreign","reduced","local","private","hindsight","growing")


def work():
    return dict(native_visits=288*3,compared_packets=288*1600,training_segments=72,
                recipient_segments=18,processed_bits=3*(72*1024+18*(1600+400+800+1200)),
                prices=288*30*1600,model_predictions=3*18*1600*(1+8+16+1+1+4+8+8),
                beta_predictions=3*18*1600*2,full_fits=3*(72+9+54+18+36),
                reduced_fits=3*72,diagnostic_forecasts=3*18*1600*4)


def bits(fragment):
    return np.unpackbits(np.frombuffer(fragment,dtype=np.uint8)).astype(np.int64)


def learned(rows,kind,stats):
    steps,mix = (128,.00001) if kind=="hindsight" else (16,.001)
    stats[FITS.index(kind)] += [1,len(rows),steps,len(rows)*rows.shape[1]*steps]
    return learn(rows,steps,mix)


def fit_sources(training,w,stats):
    # No posterior, suffix key, or destination training row enters a foreign fit.
    others = [np.vstack([item[j] for i,item in enumerate(training) if i!=w]) for j in range(8)]
    foreign = np.stack([learned(rows,"foreign",stats) for rows in others])
    reduced = np.stack([learned(rows[:,REDUCED],"reduced",stats) for rows in others])
    shuffled = np.stack([permute(foreign[i%8],i+1) for i in range(16)])
    local = learned(np.vstack(training[w]),"local",stats)
    growing = np.stack([learned(np.vstack(others[:2*g]),"growing",stats) for g in range(1,5)])
    return foreign,shuffled,local,reduced,growing


def private_weights(y,d,stats):
    return np.stack([UNIFORM]+[learned(data(y[:t],d).logL,"private",stats)
                               for t in (400,800,1200)])


def price_record(y,d,bank,stats):
    foreign,shuffled,local,reduced,growing = bank
    r = data(y,d)
    private = private_weights(y,d,stats)
    oracle = learned(r.logL,"hindsight",stats)
    # Shared computation across paired seeds. Each column uses only its own
    # initial distribution. Select a refit only for its following block.
    weights = np.vstack((UNIFORM,foreign,shuffled,local,oracle,private,growing))
    p = predict(r,weights)
    check(p.shape==(1600,35),"Wrong number of prior settings")
    frozen = predict(r,foreign,update=False)
    small = predict(r,reduced)
    tick = np.arange(1600)
    private_prediction = p[tick,27+tick//400]
    paths = np.stack([np.column_stack((r.beta,r.change_beta,p[:,0],private_prediction,
                      p[:,1+i%8],p[:,9+i],p[:,25],frozen[:,i%8],small[:,i%8],p[:,26]))
                      for i in range(16)])
    cert = diagnostic(r.logL,oracle,r.first,y,p[:,26])
    return wire(paths),wire(p[:,31:]),cert,r.first


def prepare_depth(job):
    d,streams = job
    stats = np.zeros((len(FITS),4),dtype=np.int64)
    training = [[data(bits(stream[128*j:128*j+128]),d).logL for j in range(8)]
                for stream in streams]
    records = []
    for w,stream in enumerate(streams):
        bank = fit_sources(training,w,stats)
        digests = np.array([[sha(a,"<f8") for a in (bank[0][i%8],bank[1][i],
                            bank[2],bank[3][i%8])] for i in range(16)],dtype="S64")
        rows = [price_record(bits(stream[k:k+200]),d,bank,stats) for k in OFFSETS]
        records.append((digests,rows,bank[4]))
    return records,stats


def prepare(streams):
    # This pool closes before the four paired native workers start.
    segments = [s[:1024]+bytes(OFFSETS[0]-1024)+s[OFFSETS[0]:OFFSETS[1]+200] for s in streams]
    with multiprocessing.get_context("fork").Pool(3,initializer=worker_start) as pool:
        results = pool.map(prepare_depth,[(d,segments) for d in DEPTHS],chunksize=1)
        pool.close()
        pool.join()
    return ([records for records,_ in results],np.stack([stats for _,stats in results]),
            [[bits(s[k:k+200]) for k in OFFSETS] for s in streams])


def fit(prepared,w,seed):
    return np.stack([depth[w][0][seed-1] for depth in prepared[0]])


def probe(prepared,bank,w,j,seed,y,native):
    check(np.array_equal(y,prepared[2][w][j]),"Changed recipient stream")
    records = [depth[w][1][j] for depth in prepared[0]]
    paths = np.stack([row[0][seed-1] for row in records],axis=2)
    return paths.reshape(1600,30),dict(priors=bank,bounds=np.stack([row[2] for row in records]),
                                       first=np.array([row[3] for row in records],dtype=np.int64))


def diagnostics(prepared):
    depths,stats,observations = prepared
    costs = np.empty((9,2,3,4,3))
    hashes = np.empty((9,2,3,4),dtype="S64")
    changes = np.empty((9,3,3),dtype=np.int64)
    movement = np.empty((9,3,3))
    for i,records in enumerate(depths):
        for w,(_,rows,priors) in enumerate(records):
            for j,row in enumerate(rows):
                q = row[1]
                costs[w,j,i] = home.price(observations[w][j],q)
                hashes[w,j,i] = [sha(t,"<u2") for t in q.T]
            changes[w,i] = (q[:,1:]!=q[:,:-1]).sum(axis=0)
            movement[w,i] = np.abs(np.diff(priors,axis=0)).sum(axis=1)
    return dict(grown=costs,grown_hashes=hashes,changes=changes,movement=movement,fit_stats=stats)


def history(extras,arrays):
    index = extras["grown"][:,0,:,0,2].argmin(axis=1)
    homes = np.arange(9)
    c = arrays["costs"][0,:,1]
    refs = np.stack([c[homes,7+3*i+index] for i in (0,1,2,3)],axis=1)
    visits = np.concatenate((extras["grown"][homes,1,index],refs),axis=1)/[25,100,200]
    means = visits.mean(axis=2)
    gains = -np.diff(means[:,:4],axis=1)
    omit = (gains.sum(axis=0)-gains)/8
    # Concavity of the per-key mixture likelihood and the uniform rounding
    # allowance give a lower estimate of the best possible price per depth.
    query = arrays["costs"][:,:,1,:,-1]
    ref = query[:,:,:19].min(axis=2)
    cert = arrays["bounds"][:,:,1]
    floor = (cert[...,0]-cert[...,1]-cert[...,2]).clip(min=0)
    upper = np.maximum(0,ref-floor.min(axis=2)).sum()
    from specialize.score import CHARGE
    paid = query[:,:,0].sum()+144*CHARGE
    return dict(depths=np.array(DEPTHS)[index].tolist(),
                prefixes=visits.mean(axis=0).tolist(),homes=means.tolist(),
                means=means.mean(axis=0).tolist(),adjacent=gains.mean(axis=0).tolist(),
                switches=extras["movement"][homes,index].mean(axis=0).tolist(),
                changes=extras["changes"][homes,index].sum(axis=0).tolist(),
                omit_min=omit.min(axis=0).tolist(),omit_max=omit.max(axis=0).tolist(),
                upper_pct=float(100*upper/paid),mean_slack=cert[0,:,:,1].mean(axis=0).tolist(),
                rounding=float(cert[0,0,0,2]))


if __name__=="__main__":
    home.run(sys.modules[__name__])
