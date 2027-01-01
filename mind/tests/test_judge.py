"""Protocol faults, causal scoring, and replay through the actual native learner."""
import math
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from judge.controls import calibrate, paired_guard
from judge.referee import MAX_STATE, ProtocolError, Session


BINARY = ROOT / "build/learner"

# A tiny deterministic wire peer. Special seed values deliberately break one
# protocol invariant apiece, without modifying the native learner.
_PEER = r'''
import os, struct, sys, time
read = sys.stdin.buffer.read
def send(fmt, *args):
    os.write(1, struct.pack("<" + fmt, *args))

magic, seed, width, size = struct.unpack("<IIII", read(16))
assert magic == 0x4d494e44 and len(sys.argv) == 1 and os.getcwd() == "/"
assert not set(os.environ).difference({"LC_CTYPE"})
last = struct.unpack("<I", read(size))[0] if size else 0
if seed == 11:
    sys.exit(0)
send("II", magic, 2**24 + 1 if seed == 12 else 4)
mode = 0
while True:
    cmd = read(1)
    if not cmd or cmd == b"Q":
        break
    if cmd == b"C":
        mode = struct.unpack("<I", read(4))[0]
    elif cmd == b"W":
        if seed == 18:
            time.sleep(60)
        last = struct.unpack("<I", read(4))[0]
        send("I", 128 * width + (seed == 13))
    elif cmd == b"P":
        send("H", 0 if seed == 14 else 16384 + 32768 * (last & 1) + mode)
    elif cmd in (b"0", b"1"):
        last = (2 * last + int(cmd)) & 0xffffffff
        send("I", 2 * width + (seed == 15))
    elif cmd == b"S":
        if seed == 16:
            send("H", 0)
            break
        send("I", last)
    else:
        sys.exit(1)
'''


class WireTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.folder = tempfile.TemporaryDirectory(dir=ROOT / "judge")
        cls.addClassCleanup(cls.folder.cleanup)
        cls.peer = Path(cls.folder.name) / "peer"
        cls.peer.write_text("#!" + sys.executable + "\n" + _PEER)
        cls.peer.chmod(0o700)

    def test_msb_first_log_loss_and_charges(self):
        with Session(self.peer, 0, 3) as s:
            result = s.score(b"\x80", 0, trace=True)
            self.assertEqual(result["probs"], [16384, 49152] + [16384] * 6)
            self.assertEqual(result["program_bits"], 384)
            self.assertEqual(result["steps"], 48)
            self.assertEqual(result["bytes"], 1)
            raw = 4 - 6 * math.log2(0.75)
            self.assertAlmostEqual(result["raw_bits"], raw)
            self.assertAlmostEqual(result["charged_bits"], raw + 384 + 48 / 65536)
            self.assertEqual(s.score(b"", 47), dict(program_bits=384, bytes=0, steps=0,
                                                   raw_bits=0, charged_bits=384))

    def test_invalid_parameters_and_causal_order(self):
        for seed, width, state in ((-1, 8, b""), (42, 0, b""), (42, 17, b""),
                                   (42, 1, b"x" * (MAX_STATE + 1))):
            with self.assertRaises(ValueError):
                Session(self.peer, seed, width, state)
        with Session(self.peer, 0, 1) as s:
            with self.assertRaises(ProtocolError):
                s.predict()
            with self.assertRaises(ValueError):
                s.start(48)
            with self.assertRaises(ValueError):
                s.configure(3)
            s.configure(2)
            s.start(0)
            with self.assertRaises(ProtocolError):
                s.configure(1)
            with self.assertRaises(ProtocolError):
                s.observe(1)
            self.assertEqual(s.predict(), 16386)
            for call in (s.predict, s.snapshot, lambda: s.start(1)):
                with self.assertRaises(ProtocolError):
                    call()
            with self.assertRaises(ValueError):
                s.observe(2)
            self.assertEqual(s.observe(1), 2)

    def test_invalid_or_truncated_responses_fail_closed(self):
        for seed in (11, 12, 13, 14, 15, 16):
            with self.subTest(seed=seed), self.assertRaises(ProtocolError):
                with Session(self.peer, seed, 4) as s:
                    s.score(b"ab", 0)
                    s.snapshot()
        with self.assertRaises(ProtocolError):
            Session(self.peer, 0, 4, b"bad")

    def test_timeout_reaps_the_child(self):
        with patch("judge.referee.WALL_SECONDS", 0.5):
            with self.assertRaises(TimeoutError):
                with Session(self.peer, 18, 1) as s:
                    s.start(0)
        self.assertIsNotNone(s._proc.poll())
        self.assertTrue(s._proc.stdin.closed and s._proc.stdout.closed)

    def test_paired_guard_rejects_ties_small_samples_and_noise(self):
        self.assertEqual(paired_guard([0] * 100)["one_sided_p"], 1)
        self.assertFalse(paired_guard([1] * 99)["accepted"])
        self.assertFalse(paired_guard([1] * 52 + [-1] * 48)["accepted"])
        self.assertFalse(paired_guard([-1] * 100)["accepted"])
        self.assertTrue(paired_guard([1] * 100)["accepted"])
        with self.assertRaises(ValueError):
            paired_guard([float("nan")] * 100)


@unittest.skipUnless(BINARY.is_file(), "Build mind/build/learner for integration tests")
class NativeTests(unittest.TestCase):
    def test_unseen_suffix_cannot_change_prefix_predictions(self):
        prefix = (ROOT / "core/box.c").read_bytes()[:19]
        with Session(BINARY, 900, 4) as a, Session(BINARY, 900, 4) as b:
            left = a.score(prefix + b"\x00", 0, trace=True)
            right = b.score(prefix + b"\xffextra", 0, trace=True)
        # Even the prediction for the first differing bit must match.
        n = 8 * len(prefix) + 1
        self.assertEqual(left["probs"][:n], right["probs"][:n])

    def test_in_context_and_across_world_restore_are_identical(self):
        with Session(BINARY, 123, 4) as live:
            live.configure(1)
            live.score((ROOT / "core/box.c").read_bytes()[:96], 1)
            blob = live.snapshot()
            with Session(BINARY, 123, 4, blob) as resumed:
                with self.assertRaises(ProtocolError):
                    resumed.configure(0)
                self.assertEqual(resumed.snapshot(), blob)
                for bit in [1, 0, 1, 1, 0, 0, 1, 0]:
                    self.assertEqual(live.predict(), resumed.predict())
                    self.assertEqual(live.observe(bit), resumed.observe(bit))
                self.assertEqual(live.snapshot(), resumed.snapshot())
                self.assertEqual(live.score(b"next", 2, True), resumed.score(b"next", 2, True))
                self.assertEqual(live.snapshot(), resumed.snapshot())

    def test_100_noop_pairs_and_calibration_controls(self):
        donors = [ROOT / f"worlds/data/{i:02}.bin" for i in range(6)]
        paths = [p for p in donors if p.is_file()] or [ROOT / "core/box.c"]
        result = calibrate(BINARY, paths)
        self.assertTrue(result["passed"])
        self.assertEqual(result["null"]["ties"], 100)
        self.assertEqual(len({(r["path"], r["offset"]) for r in result["trials"]}), 100)


if __name__ == "__main__":
    unittest.main()
