"""Synthetic wire, causality and restart tests with no donor checkpoint."""
from copy import deepcopy
from hashlib import sha256
from math import fsum, log2
from struct import pack
import unittest
from unittest.mock import Mock

import numpy as np

from judge.coupled import BINARY, CoupledSession
from judge.innovation import _decode, _inputs, _score, observe, wake


DATA = bytes((i*71 + i*i*19 + 17) % 256 for i in range(200))
SEED = 23


def transform(data):
    """Scalar causal sign predictor using three earlier raw observations."""
    raw, mask, errors = [], [], []
    for byte in data:
        for shift in range(7, -1, -1):
            vote = sum((2*raw[-lag]-1)*weight for lag, weight in ((1, 3), (5, -2), (17, 1))
                       if len(raw) >= lag)
            mask.append(vote > 0)
            bit = (byte >> shift) & 1
            errors.append(bit ^ mask[-1])
            raw.append(bit)
    encoded = bytes(sum(errors[i+j] << (7-j) for j in range(8)) for i in range(0, 1600, 8))
    return raw, np.array(mask), encoded


class InnovationWireTests(unittest.TestCase):
    def test_exact_wire_complement_and_endpoint_rounding(self):
        q = np.array([[1, 65535], [65535, 1], [32767, 32769], [32768, 32768],
                      [12345, 54321]], dtype=np.uint16)
        mask = np.array([True, True, True, True, False])
        decoded = _decode(q, mask)
        np.testing.assert_array_equal(decoded, [[65535, 1], [1, 65535], [32769, 32767],
                                                [32768, 32768], [12345, 54321]])
        np.testing.assert_array_equal(_decode(decoded, mask), q)
        for bit in (0, 1):
            price = decoded if bit else 65536-decoded
            residual = np.where((bit ^ mask)[:, None], q, 65536-q.astype(int))
            np.testing.assert_array_equal(price, residual)

    def test_inputs_and_integer_switches(self):
        raw, mask, encoded = transform(DATA)
        y, switch = _inputs(DATA, mask.astype(np.uint8))
        np.testing.assert_array_equal(y, raw)
        self.assertEqual(np.packbits(y ^ switch).tobytes(), encoded)
        for bad in (mask[:-1], mask[:, None], np.full(1600, 2), np.full(1600, -1)):
            with self.assertRaises(ValueError):
                observe(SEED, DATA, bad)
        with self.assertRaises(ValueError):
            observe(SEED, DATA[:-1], mask)


@unittest.skipUnless(BINARY.is_file(), "Requires the original build/coupled worker")
class InnovationNativeTests(unittest.TestCase):
    def native(self, data):
        raw, mask, encoded = transform(data)
        with CoupledSession(SEED, arm="local") as worker:
            result = worker.score(encoded, 9, trace=True, pipelined=False)
        votes = [[65536-p[slot] if flip else p[slot]
                  for p, flip in zip(result["packets"], mask, strict=True)] for slot in (0, 14)]
        return result, votes, raw, mask

    def test_native_prices_all_prefixes_and_byte_81_restart(self):
        result, votes, raw, mask = self.native(DATA)
        costs, digests, steps = observe(SEED, DATA, mask)
        self.assertEqual((costs.shape, costs.dtype, steps), ((2, 3), np.float64, 51200))
        for i, name in enumerate(("joint", "ada_delay")):
            self.assertEqual(digests[i], sha256(pack("<1600H", *votes[i])).hexdigest())
            bits = [-log2((q if bit else 65536-q)/65536) for bit, q in zip(raw, votes[i])]
            for j, (n, key) in enumerate(((200, "prefix25"), (800, "prefix100"), (1600, "raw_bits"))):
                self.assertEqual(costs[i, j], result["rates"][name][key])
                self.assertAlmostEqual(costs[i, j], fsum(bits[:n]), places=10)
        receipt = wake(SEED, DATA, mask, digests)
        self.assertTrue(receipt["matched"])
        self.assertEqual(receipt["trace"], result["all_sha256"])
        self.assertEqual(receipt["digests"], list(digests))
        self.assertEqual(receipt["next_predictions"], 952)
        self.assertEqual(receipt["steps"], 132864)

    def test_changed_suffix_cannot_change_first_different_forecast(self):
        cut = 703
        changed = bytearray(DATA)
        for i in range(cut, 1600):
            changed[i // 8] ^= 1 << (7-i % 8)
        before, left, _, a = self.native(DATA)
        after, right, _, b = self.native(bytes(changed))
        np.testing.assert_array_equal(a[:cut+1], b[:cut+1])
        self.assertEqual(before["packets"][:cut+1], after["packets"][:cut+1])
        for x, y in zip(left, right):
            self.assertEqual(x[:cut+1], y[:cut+1])
            self.assertNotEqual(x[cut+1:], y[cut+1:])
        costs, hashes, _ = observe(SEED, bytes(changed), b)
        for i, name in enumerate(("joint", "ada_delay")):
            self.assertEqual(costs[i, 0], before["rates"][name]["prefix25"])
            self.assertEqual(hashes[i], sha256(pack("<1600H", *right[i])).hexdigest())

    def test_identity_and_rejection_of_corrupt_receipts(self):
        mask = np.zeros(1600, dtype=bool)
        with CoupledSession(SEED, arm="local") as worker:
            result = worker.score(DATA, 9, trace=True)
        _, digests, _ = observe(SEED, DATA, mask)
        for i, slot in enumerate((0, 14)):
            wire = b"".join(pack("<H", row[slot]) for row in result["packets"])
            self.assertEqual(digests[i], sha256(wire).hexdigest())
        y, _ = _inputs(DATA, mask)
        session = Mock(replay=0, prior=bytes(256))
        for failure in ("unpriced_head", "steps", "program_bits", "price"):
            bad = deepcopy(result)
            if failure == "unpriced_head":
                row = bad["packets"][12]
                bad["packets"][12] = row[:-1] + (1 + row[-1] % 65535,)
            elif failure == "price":
                bad["rates"]["ada_delay"]["prefix100"] += .125
            else:
                bad[failure] -= 1
            session.score.return_value = bad
            with self.subTest(failure=failure), self.assertRaises(ValueError):
                _score(session, y, mask)


if __name__ == "__main__":
    unittest.main()
