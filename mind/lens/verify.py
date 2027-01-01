"""Check receipts and recompute the three public decisions without a new data run."""
import csv
import json
from pathlib import Path

from birth.screen import summarize as birth_summary, files as birth_files
from compare import digest
from hiring.controls import check
from lens.report import render, standalone
from lens.run import protocol, refs
from lens.screen import DEST, summarize as lens_summary, files as lens_files
from lens.stats import analyze


def read(path):
    with path.open() as source:
        return list(csv.DictReader(source))


def screen(path,summary,files):
    result = json.loads(path.read_text())
    csv_path = path.with_name("home.csv")
    check(result["files"]==files() and result["home_sha256"]==digest(csv_path),
          "Changed screen or evidence")
    rows = read(csv_path)
    for r in rows:
        for k,v in r.items():
            if k.endswith("sha256"):
                continue
            r[k] = json.loads(v)
    for k,v in summary(rows).items():
        check(v==result[k],f"Inconsistent diagnostic {k}")
    return result["eligible"]


def main():
    check(screen(DEST/"screen.json",lens_summary,lens_files),"Invalid lens decision")
    d = json.loads((DEST/"summary.json").read_text())
    check(d["files"]==protocol(),"Changed build")
    for p,v in d["evidence"].items():
        check(digest(DEST/p)==v,f"Changed evidence {p}")
    rows = read(DEST/"targets.csv")
    result = analyze(rows)
    for g,values in result["generations"].items():
        for arm,v in values["arms"].items():
            v["standalone_bpb"] = standalone(v["raw_bpb"]["200"],int(g),arm)
    check(all(d[k]==v for k,v in result.items()), "Decision mismatch")
    check(render(d)==(DEST/"RESULTS.md").read_text(),"Changed report")
    references = {s:refs(s) for s in range(1,17)}
    records = read(DEST/"donors.csv")+read(DEST/"traces.csv")
    for r in records:
        key = (int(r["generation"]),int(r["world"]),r.get("stage","home"))
        check(references[int(r["seed"])].pop(key)==r["trust_sha256"],"Baseline change")
    check(not any(references.values()),"Missing reference")
    check(not result["qualified"],"Birth diagnostic cannot follow a pass")
    decision = screen(Path("birth/results/summary.json"),birth_summary,birth_files)
    print(f'Verified {len(d["files"])} lens digests, {len(records)} traces, '
          f'{len(rows)} target rows and all decisions. Birth eligible = {decision}')


if __name__=="__main__":
    main()
