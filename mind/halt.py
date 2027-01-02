"""Stop only the driver holding this worktree's exclusive lock."""
import fcntl
import os
from pathlib import Path
import signal


def stop():
    lock = Path("local/comparison.lock")
    if not lock.is_file():
        return
    with lock.open() as fd:
        try:
            fcntl.flock(fd,fcntl.LOCK_EX | fcntl.LOCK_NB)
            return
        except BlockingIOError:
            pass
        pid=int(fd.read())
        root=Path(f"/proc/{pid}")
        handle=os.pidfd_open(pid)
        try:
            args=(root/"cmdline").read_bytes().split(b"\0")
            drivers = {b"steering.run", b"steering.stream", b"steering.verify", b"links.screen", b"links.order", b"links.diagnostic", b"novelty.pool", b"novelty.screen", b"novelty.order", b"novelty.diagnostic", b"copula.wire", b"copula.warm", b"copula.screen", b"copula.order", b"copula.diagnostic", b"displacement.confidence", b"displacement.sequence", b"displacement.screen", b"displacement.order", b"displacement.diagnostic", b"influence.alignment", b"influence.screen", b"influence.order", b"influence.diagnostic", b"branching_memory.screen", b"branching_memory.order", b"branching_memory.diagnostic", b"consolidation.validation", b"consolidation.screen", b"consolidation.bound", b"consolidation.order", b"regimes.carryover", b"regimes.screen", b"regimes.order", b"regimes.bound", b"duration.rates", b"duration.order", b"duration.partition", b"duration.screen", b"merging.matching", b"merging.order", b"merging.veto", b"merging.screen", b"causes.normalization", b"causes.timescale", b"causes.generalization", b"causes.screen", b"span.capacity", b"span.screen", b"edges.screen", b"carry.prior", b"carry.screen", b"interleave.hindsight", b"interleave.screen", b"roles.alignment", b"roles.screen", b"phrases.history", b"phrases.screen", b"automata.range_check", b"automata.screen", b"pooling.screen", b"branching.sources", b"branching.chronology", b"branching.screen", b"renewal.screen", b"cursor.replay", b"cursor.screen", b"plasticity.history", b"plasticity.screen", b"calibration.screen", b"innovation.screen", b"coalition.screen", b"neighborhood.history", b"neighborhood.screen", b"graft.screen", b"specialize.screen", b"predictive.null", b"cycle.screen", b"predictive.screen", b"lagcheck.screen", b"recall.screen", b"coupled.controls", b"coupled.run", b"writegate.screen", b"interaction.screen", b"protect.screen", b"fusion.intervene", b"fusion.run", b"fusion.screen", b"birth.screen",
                       b"lens.screen", b"lens.run", b"trust.run", b"trust.screen",
                       b"hiring.run", b"judge.foreign", b"judge.reallocate"}
            drivers.update({b"setread.screen", b"setread.verify", b"setread.order", b"setread.report", b"setread.binding", b"setread.calibration"})
            drivers.update({b"edits.screen", b"edits.verify", b"edits.report", b"edits.order", b"edits.diagnostic"})
            drivers.update({b"align.screen", b"align.verify", b"align.report", b"align.order", b"align.intervention", b"align.feedback"})
            drivers.update({b"horizon.screen", b"horizon.verify", b"horizon.order", b"horizon.report", b"horizon.diagnostic", b"horizon.dwell"})
            drivers.update({b"factor.screen", b"factor.verify", b"factor.order", b"factor.report", b"factor.diagnostic", b"factor.adaptive"})
            drivers.update({b"parse.screen", b"parse.verify", b"parse.order", b"parse.report", b"parse.diagnostic", b"parse.routing"})
            drivers.update({b"lift.screen", b"lift.verify", b"lift.order", b"lift.report", b"lift.diagnostic", b"lift.stability", b"lift.symmetry"})
            drivers.update({b"pulse.screen", b"pulse.verify", b"pulse.order", b"pulse.report", b"pulse.diagnostic", b"pulse.pairing", b"pulse.attribution"})
            if ((root/"cwd").resolve()!=Path.cwd() or
                (not drivers.intersection(args) and
                 not any(Path(os.fsdecode(a)).name in ("compare.py","lifetime.py") for a in args))):
                raise RuntimeError("Driver identity mismatch")
            signal.pidfd_send_signal(handle, signal.SIGTERM)
        finally:
            os.close(handle)


if __name__=="__main__":
    stop()
