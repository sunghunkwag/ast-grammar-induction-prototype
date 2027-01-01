"""Compare the next predictions and the complete state after a remote restore."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from checkpoint import load, fetch
from judge.referee import Session


def verify(local):
    binary=Path("build/learner")
    with TemporaryDirectory(dir="build") as folder:
        remote=Path(folder)/"remote.ckpt"
        tip=fetch(remote)
        state,meta=load(local)
        duplicate,labels=load(remote)
        if state!=duplicate or meta!=labels:
            raise ValueError("Remote and local states differ")
        if meta["files"]["build/learner"] != sha256(binary.read_bytes()).hexdigest():
            raise ValueError("Use the original binary")
        data=Path("worlds/data/00.bin").read_bytes()[8192:8256]
        with Session(binary,meta["seed"],meta["width"],state) as live, \
             Session(binary,meta["seed"],meta["width"],duplicate) as restored:
            if restored.snapshot()!=state:
                raise ValueError("Initial state mismatch")
            a=live.score(data,0,trace=True)
            b=restored.score(data,0,trace=True)
            after=live.snapshot()
            if a!=b or after!=restored.snapshot() or after==state:
                raise ValueError("The continuations were different or did not advance")
        return dict(branch="mind/live-state",commit=tip,verified=True,
                    checkpoint_sha256=sha256(remote.read_bytes()).hexdigest(),
                    state_sha256=sha256(state).hexdigest(),after_sha256=sha256(after).hexdigest(),
                    identical_next_predictions=len(a["probs"]),identical_after_state=True,
                    state_bytes=len(state),compressed_bytes=remote.stat().st_size)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path",type=Path,nargs="?",default=Path("local/comparison.ckpt"))
    print(json.dumps(verify(parser.parse_args().path),indent=2))
