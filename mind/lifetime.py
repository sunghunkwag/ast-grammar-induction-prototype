"""Carry one existing mind forward through public streams with no rewind or wrap."""
import argparse
import hashlib
import json
from pathlib import Path
import time

from checkpoint import save,load,fetch,publish
from compare import BASE,BINARY,LATEST,WIDTH,calibrations,inputs,lock,digest
from halt import stop

from judge.referee import Session

TARGET=BASE/"lifetime.ckpt"
EXTENSION=Path("worlds/extension.tsv")
PORTION=512
N=24


def advance(rounds, remote, recover):
    with lock():
        expected=calibrations()
        streams=inputs()
        streams.update(inputs(EXTENSION))
        if set(streams)!=set(range(N)):
            raise ValueError("Expected 24 public streams")
        if recover:
            fetch(TARGET)
        state,meta=load(TARGET if TARGET.exists() else LATEST)
        if (meta["files"]!=expected or meta["seed"]!=16 or meta["width"]!=WIDTH
                or len(meta["jobs"])!=96 or meta["jobs"][-1]["mode"]!="shared"):
            raise ValueError("Expected the predeclared final shared donor state")
        if meta.setdefault("extension_sha256",digest(EXTENSION))!=digest(EXTENSION):
            raise ValueError("Extension changed")
        if meta.setdefault("driver",digest(Path(__file__)))!=digest(Path(__file__)):
            raise ValueError("Driver changed")
        ledger=meta.setdefault("life",[])
        goal=(len(ledger)//N+rounds)*N
        since=time.monotonic()
        while len(ledger)<goal:
            turn,world=divmod(len(ledger),N)
            # The donor prefix trained this lifetime. Exclude the evaluation prefix
            # even though the test processes were isolated from the donor state.
            start=(512 if world<9 else 200 if world<15 else 0)+PORTION*turn
            chunk=streams[world][start:start+PORTION]
            if len(chunk)!=PORTION:
                raise EOFError(f"Stream {world} exhausted. Preserving progress without replay.")
            with Session(BINARY,meta["seed"],WIDTH,state) as s:
                row=s.score(chunk,world)
                state=s.snapshot()
            entry=dict(round=turn+1,world=world,start=start,**row,
                       state_sha256=hashlib.sha256(state).hexdigest())
            ledger.append(entry)
            save(TARGET,state,meta)
            print(json.dumps(entry),flush=True)
            if remote and (time.monotonic()-since>=1750 or len(ledger)==goal):
                print("Published",publish(TARGET),flush=True)
                since=time.monotonic()


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rounds",type=int,default=1)
    parser.add_argument("--publish",action="store_true")
    parser.add_argument("--recover-remote",action="store_true")
    parser.add_argument("--stop",action="store_true")
    args=parser.parse_args()
    if args.stop:
        stop()
    elif args.rounds<1:
        parser.error("Supply a positive number of rounds")
    else:
        advance(args.rounds,args.publish,args.recover_remote)
