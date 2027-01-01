"""Run once or independently recheck the fixed-data sign analysis."""
import json
from pathlib import Path
import signal
import time

import numpy as np

from compare import cpu,digest,lock
from hiring.controls import check
from hiring.run import interrupt
from innovation.count import extract,summary
from innovation.screen import DEST
from innovation.verify import verify
from predictive.screen import streams

FILES=("innovation/DIAGNOSTIC.md","innovation/count.py","innovation/diagnostic.py",
       "innovation/growing.py","tests/test_growing.py","tests/test_innovation_count.py",
       "innovation/results/summary.json")
ARCHIVE=DEST/"signs.npz"
RECEIPT=DEST/"signs.json"


def main():
    with lock():
        signal.signal(signal.SIGTERM,interrupt)
        start,used=time.monotonic(),cpu()
        verify()
        files={p:digest(Path(p)) for p in FILES}
        with np.load(DEST/"paths.npz",allow_pickle=False) as data:
            original,filters=data["costs"],data["filters"]
        exists=RECEIPT.exists()
        if exists:
            doc=json.loads(RECEIPT.read_text())
            check(doc["files"]==files and doc["archive"]==digest(ARCHIVE),"Changed diagnostic files")
            with np.load(ARCHIVE,allow_pickle=False) as raw:
                values=dict(raw)
        else:
            values=extract(streams(),filters)
        results=summary(values,original)
        output=dict(files=files,results=results,reconstructed_fits=16*9*2,additional_fits=9*4,
                    reconstructed_rows=16*9*2*7680,unique_growing_rows=9*8*960,
                    logical_growing_rows=9*10*8*2*960,refits=(16*9*2+9*4)*16,
                    positions=(16*9*2*10+9*4*3)*1600,native_steps=0)
        if exists:
            check(all(doc[k]==v for k,v in output.items()),"Diagnostic summary drift")
        else:
            check(files=={p:digest(Path(p)) for p in FILES},"Diagnostic code changed")
            np.savez_compressed(ARCHIVE,**values)
            output.update(archive=digest(ARCHIVE),cpu_s=cpu()-used,elapsed_s=time.monotonic()-start)
            tmp=RECEIPT.with_suffix(".tmp")
            tmp.write_text(json.dumps(output,indent=2,allow_nan=False)+"\n")
            tmp.replace(RECEIPT)
        print("Checked sign controls",results["query"]["distinct_in_visit"],output["positions"])


if __name__=="__main__":
    main()
