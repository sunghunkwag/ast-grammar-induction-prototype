"""Publish or verify the final coupled checkpoint on a separate single-tip ref."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory

import checkpoint
from compare import cpu, digest, lock
from hiring.controls import check
from coupled.run import inputs, path, protocol
from judge.coupled import CoupledSession

REF = "refs/heads/mind/coupled-state"
SEED = 16


def first_publication(local):
    """Create a parentless checkpoint on a previously absent ref, by plain push."""
    blob = local.read_bytes()
    with checkpoint._isolated() as (repo, revision):
        git = checkpoint._git
        info = f"sha256 {sha256(blob).hexdigest()}\nrevision {revision}\n".encode()
        tree = []
        for name, data in (("STATE.txt", info), ("latest.ckpt", blob)):
            oid = git(repo, "hash-object", "-w", "--stdin", data=data).strip().decode()
            tree.append(f"100644 blob {oid}\t{name}\n")
        tree_id = git(repo, "mktree", data="".join(tree).encode()).strip().decode()
        tip = git(repo, "commit-tree", "--no-gpg-sign", tree_id,
                  data=checkpoint._MESSAGE).strip().decode()
        git(repo, "push", "--no-follow-tags", "--recurse-submodules=no", "origin", f"{tip}:{REF}")
        return tip


def verify(publish=False):
    start = cpu()
    files = protocol()
    sources = inputs()
    local = path(SEED)
    # Isolate this ref even when callers import both the V1 and V2 tools.
    previous = checkpoint._REF
    try:
        checkpoint._REF = REF
        if publish:
            state,meta = checkpoint.load(local)
            check(meta["seed"]==SEED and meta["files"]==files and len(meta["states"])==4
                  and sha256(state).hexdigest()==meta["states"][-1],"Wrong publication")
            with checkpoint._isolated() as (repo,revision):
                current,_ = checkpoint._remote(repo,revision)
                check(not current,"Publication already exists. Use verification mode.")
            tip = first_publication(local)
        with TemporaryDirectory(dir="build") as home:
            remote = Path(home)/"state.ckpt"
            actual = checkpoint.fetch(remote)
            if publish:
                check(actual==tip and remote.read_bytes()==local.read_bytes(),"Remote mismatch")
            restored,labels = checkpoint.load(remote)
            remote_sha = digest(remote)
            size = remote.stat().st_size
    finally:
        checkpoint._REF = previous
    check(labels["files"]==files and labels["seed"]==SEED and len(labels["states"])==4,
          "Remote protocol mismatch")
    count = 0
    with CoupledSession(SEED) as clean, CoupledSession(SEED,restored) as copy:
        for g in range(4):
            for w in range(9):
                lo = g*256
                record = clean.score(sources[w][lo:lo+256],w)
                count += record["steps"]
                check(dict(seed=SEED,generation=g+1,world=w,**record)==labels["homes"][9*g+w],
                      "Fresh reconstruction has different scores")
            check(sha256(clean.snapshot()).hexdigest()==labels["states"][g],
                  "Fresh reconstruction has different donor state")
        check(clean.snapshot()==copy.snapshot()==restored,"Restored state changed")
        clean_birth=clean.snapshot()
        chunk = sources[0][1024:1088]
        a,b = (s.score(chunk,0,True) for s in (clean,copy))
        count += a["steps"] + b["steps"]
        advanced = clean.snapshot()
        check(a==b and advanced==copy.snapshot() and advanced!=restored,
              "Fresh and restored continuations differ")
    forks = {}
    for arm in ("pool","joint"):
        with (CoupledSession(SEED,restored,arm=arm) as remote_copy,
              CoupledSession(SEED,clean_birth,
                            arm=arm) as fresh_copy):
            # Continue the same newborn on both separately reconstructed states.
            x,y = (child.score(sources[9][:200],9) for child in (remote_copy,fresh_copy))
            saved, = [r for r in labels["traces"] if r["arm"]==arm and
                      r["generation"]==4 and r["world"]==9]
            count += x["steps"] + y["steps"]
            check(x==y and x["trace_sha256"]==saved["trace_sha256"] and x["all_sha256"]==saved["all_sha256"] and
                  remote_copy.snapshot()==fresh_copy.snapshot(),"Birth replay differs")
            forks[arm] = x["all_sha256"]
    return dict(verified_births=forks,branch=REF,commit=actual,checkpoint_sha256=remote_sha,
                checkpoint_bytes=size,seed=SEED,matched_donor_states=4,matched_home_visits=36,
                state_sha256=sha256(restored).hexdigest(),state_bytes=len(restored),
                next_predictions=len(a["packets"]),after_sha256=sha256(advanced).hexdigest(),
                identical_state=True,steps=count,cpu_seconds=cpu()-start)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--publish",action="store_true")
    with lock():
        print(json.dumps(verify(parser.parse_args().publish),indent=2))
