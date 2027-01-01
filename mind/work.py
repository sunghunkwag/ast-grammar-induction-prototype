"""Reconcile neuron work across the published measurements, including diagnostics."""
import csv
import json
from pathlib import Path


def ledger(folder=Path("results")):
    def read(name):
        return json.loads((folder/(name+".json")).read_text())
    def steps(name):
        with (folder/(name+".csv")).open() as f:
            return sum(int(r["steps"]) for r in csv.DictReader(f))
    controls = read("controls")
    panels = read("null_panels")
    paths = {
        "paired_training_and_evaluation": steps("paired"),
        "additional_solo_replay_and_evaluation": steps("reallocation"),
        "continuation": steps("lifetime"),
        "hiring_oracle": read("oracle")["total"]["steps"],
        "foreign_sponsor_oracle": read("foreign")["all_diagnostic_steps"],
        "reconstruction_from_birth": read("from-birth")["steps"],
        "remote_continuations": sum(read(n)["identical_next_predictions"]*2*16
                                    for n in ("comparison-wake","continued-wake")),
        "judge_initial_pairs": len(controls["trials"])*2*controls["bytes_per_trial"]*16*controls["width"],
        "judge_null_and_suffix_panels": panels["paired_bytes"]*3*panels["steps_per_byte"],
        "judge_throughput": controls["judge_throughput"]["score"]["steps"]
                            *len(controls["judge_throughput"]["bits_per_wall_second"]),
        "kernel_timing_initial": sum(t["steps"] for t in read("rate-initial")["trials"]),
        "kernel_timing_final": sum(t["steps"] for t in read("rate")["trials"]),
    }
    if paths["paired_training_and_evaluation"] != 3*14352384 or paths[
            "additional_solo_replay_and_evaluation"] != 96*(400+2304*3)*128:
        raise ValueError("Study step budget mismatch")
    return dict(neuron_steps=paths, total=sum(paths.values()),
                scope="One copy of each published measurement, including shadow work and diagnostics. "
                      "Excludes software tests, setup, build, downloads, retries and unpublished probes. "
                      "Step totals do not measure judge or orchestration CPU work.")


if __name__ == "__main__":
    print(json.dumps(ledger(),indent=2))
