"""Local-only check of all bounded home receipts and inherited G4 checkpoints."""
from hashlib import sha256
import json

import numpy as np

from cursor import screen as copying
from cursor.verify import verify as verify_copy
from hiring.controls import check
from plasticity import screen as updates
from plasticity.verify import verify as verify_updates
from predictive.screen import restore,streams


def compare(screen,read,doc):
    version = sha256(json.dumps(doc["files"],sort_keys=True).encode()).hexdigest()
    with np.load(screen.DEST/"paths.npz",allow_pickle=False) as f:
        table = [f[key] for key in screen.FIELDS]
    for i in range(16):
        arrays,info = read(screen.ROOT/f"seed-{i+1:02}.npz",i+1,version)
        check(info==doc["work"][i] and all(np.array_equal(a,t[i]) for a,t in
              zip(arrays,table,strict=True)), "Changed seed or local receipt")


def main():
    check(min(map(len,streams()))>=6825, "Home streams unavailable")
    for seed in range(1,17):
        restore(seed)
    compare(updates,updates.read_seed,verify_updates())
    compare(copying,copying.receipt,verify_copy())
    print("Verified 16 G4 donors and all 32 local receipts against public archives")


if __name__=="__main__":
    main()
