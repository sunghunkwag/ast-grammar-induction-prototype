"""Local-only operational checks. No running experiment is signalled."""
import csv
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from judge.referee import Session
import summarize


class Operations(unittest.TestCase):
    def test_summary_accepts_only_complete_observations(self):
        with self.assertRaises(ValueError):
            summarize.flatten([])
        with self.assertRaises(ValueError):
            summarize.interval([0.0] * 15)

    def test_saved_summary(self):
        dest = Path("results")
        data = json.loads((dest/"summary.json").read_text())
        with (dest/"paired.csv").open() as file:
            rows = [{k: (v if k=="mode" else float(v)) for k,v in r.items() if v}
                    for r in csv.DictReader(file)]
        self.assertEqual(len(rows), 1440)
        self.assertEqual(data["newcomers"],summarize.summarize(rows)["newcomers"])
        for row in rows:
            self.assertEqual(row["charged_bits"],row["raw_bits"]+row["program_bits"]+row["steps"]/65536)

    def test_stop_only_the_local_driver(self):
        stop = str(Path("halt.py").resolve())
        with tempfile.TemporaryDirectory(dir="build") as folder:
            root = Path(folder)
            (root/"local").mkdir()
            (root/"lifetime.py").write_text(
                "import fcntl,os,time\nf=open('local/comparison.lock','w')\n"
                "fcntl.flock(f,fcntl.LOCK_EX)\nprint(os.getpid(),file=f,flush=True)\n"
                "print('ready',flush=True)\ntime.sleep(20)\n")
            with subprocess.Popen([sys.executable,"lifetime.py"],cwd=root,stdout=subprocess.PIPE) as p:
                try:
                    self.assertEqual(p.stdout.readline(),b"ready\n")
                    subprocess.run([sys.executable,stop],cwd=root,check=True,timeout=4)
                    self.assertEqual(p.wait(timeout=4),-15)
                finally:
                    if p.poll() is None:
                        p.terminate()
            subprocess.run([sys.executable,stop],cwd=root,check=True,timeout=4)

    def test_private_memory_and_revisit(self):
        # The complete stream must be recoverable after switching out and back.
        data = Path("core/mind.c").read_bytes()
        with Session(Path("build/learner"),7,8) as a, Session(Path("build/learner"),7,8) as b:
            a.configure(1)
            b.configure(1)
            a.score(data[:80],0)
            b.score(data[:80],0)
            a.score(data[80:160],1)
            self.assertEqual(a.score(data[160:200],0,True),b.score(data[160:200],0,True))


if __name__=="__main__":
    unittest.main()
