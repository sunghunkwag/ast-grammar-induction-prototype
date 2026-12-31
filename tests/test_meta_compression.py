"""Check lossless compression feedback and isolation of the source corpus."""

from hashlib import sha256
from pathlib import Path
import sysconfig
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
import zlib

from weng_hl import meta_compression as compression


class CompressionTests(unittest.TestCase):
    def test_replay_and_measurements(self):
        root = Path(sysconfig.get_path("stdlib"))
        seeds = [493000, 493001, 493002]
        result = compression.collect(None, seeds, 2)
        self.assertEqual(result, compression.collect(root, seeds, 1))
        self.assertEqual(len(set(result["actions"])), 12)
        self.assertEqual(len({r["sha256"] for r in result["rows"]}), len(seeds))
        for seed, row in zip(seeds, result["rows"], strict=True):
            original = (root / row["file"]).read_bytes()
            self.assertEqual(row["seed"], seed)
            self.assertEqual(row["sha256"], sha256(original).hexdigest())
            self.assertEqual(row["original_bytes"], len(original))
            self.assertEqual(len(row["values"]), 12)
            self.assertEqual(row["compressed_bytes"][3],
                             len(zlib.compress(original, level=6, wbits=-15)))
            for size, value in zip(row["compressed_bytes"], row["values"], strict=True):
                self.assertEqual(value, max(0, 1 - size / len(original)))

    def test_corpus_deduplicates_and_ignores_external_files(self):
        with TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "ast.py").write_bytes(b"a" * 800)
            (root / "abc.py").write_bytes(b"a" * 800)
            (root / "string.py").write_bytes(b"x")
            package = root / "site-packages"
            package.mkdir()
            (package / "__init__.py").write_bytes(b"third-party" * 100)
            corpus = compression._corpus(root)
            self.assertEqual(len(corpus), 1)
            self.assertEqual(corpus[0][1][0], "abc.py")
            with self.assertRaisesRegex(ValueError, "interpreter"):
                compression.collect(root, [0], 1)

    def test_invalid_requests_and_failed_round_trip(self):
        for seeds, workers in (([], 1), ([-1], 1), ([0], 0), ([1, 1], 1)):
            with self.assertRaises(ValueError):
                compression.collect(None, seeds, workers)
        with patch.object(compression.zlib, "decompress", return_value=b"corrupted"):
            with self.assertRaisesRegex(RuntimeError, "round trip"):
                compression.collect(None, [493000], 1)
