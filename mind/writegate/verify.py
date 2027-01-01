"""Recompute the write-gate screen from all 25 fixed interventions."""
import csv
import json
from math import fsum, isclose
from pathlib import Path

from compare import digest
from hiring.controls import check
from writegate.screen import FILES, ROOT, summarize


def verify():
    doc = json.loads((ROOT/"summary.json").read_text())
    check(doc["home_sha256"]==digest(ROOT/"home.csv"), "Changed trial results")
    check(set(doc["files"])==set(FILES), "Missing input metadata")
    for name, sha in doc["files"].items():
        if name.startswith("build/") and not Path(name).exists():
            continue
        check(sha==digest(Path(name)), "Changed write experiment")
    with (ROOT/"home.csv").open() as f:
        rows = list(csv.DictReader(f))
    summary = summarize(rows)
    check(all(doc[k]==v for k,v in summary.items()), "Inconsistent summary")
    # Independent direct sum without selecting on the earlier block.
    query = [[float(r[f"path{i}"]) for i in range(25)] for r in rows if r["phase"]=="query"]
    save = fsum(min(q[:5])-min(q[:15]) for q in query)
    charge = fsum(q[0]+5504+51200/65536 for q in query)
    check(isclose(save/charge*100,summary["pooled"]["query_incremental_pct"],abs_tol=1e-10)
          and (save*50>=charge)==(summary["decision"]=="implement"), "Changed decision")
    return doc


if __name__=="__main__":
    d = verify()
    print(d["decision"], d["pooled"]["query_incremental_pct"], d["steps"])
