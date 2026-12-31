"""Check deterministic selection and lossless measurement on fixture headers."""

from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from weng_hl import meta_headers


class HeaderTests(unittest.TestCase):
    def test_internal_headers_are_isolated(self):
        with TemporaryDirectory() as folder:
            root = Path(folder)
            cxx = root / "c++" / "14"
            for name in meta_headers.INTERNAL_DIRS:
                (cxx / name).mkdir(parents=True)
            data = b"GNU ISO C++ Library" * 32
            (cxx / "vector").write_bytes(data)
            (cxx / "bits" / "vector.tcc").write_bytes(data + b"a")
            (cxx / "ext" / "extra.h").write_bytes(data + b"b")
            (cxx / "debug" / "copy.h").write_bytes(data + b"b")
            (cxx / "debug" / "link.h").symlink_to(cxx / "vector")
            public = meta_headers._corpus(root)
            internal = meta_headers._corpus(root, internal=True)
            self.assertEqual(len(internal), 2)
            self.assertTrue(set(dict(public)).isdisjoint(dict(internal)))
            with patch.object(meta_headers, "_corpus", return_value=internal) as corpus:
                table = meta_headers.collect(20, 2, 1, internal=True)
                corpus.assert_called_once_with(Path("/usr/include"), internal=True)
                self.assertEqual(table["selection"]["order"], "sha256")
                self.assertEqual([r["seed"] for r in table["rows"]], [20, 21])

    def test_selection_and_round_trip(self):
        with TemporaryDirectory() as folder:
            root = Path(folder)
            cxx = root / "c++" / "14"
            cxx.mkdir(parents=True)
            c = b"This file is part of the GNU C Library" * 32
            (root / "first.h").write_bytes(c)
            (root / "second.h").write_bytes(c)
            (root / "skip.py").write_bytes(c + b"x")
            (root / "third.h").write_bytes(b"x" * 1024)
            (cxx / "vector").write_bytes(b"GNU ISO C++ Library" * 32)
            (root / "alias.h").symlink_to(root / "first.h")
            (cxx / "internal").mkdir()
            (cxx / "internal" / "skip.h").write_bytes(b"GNU ISO C++ Library" * 64)
            files = meta_headers._corpus(root)
            self.assertEqual(files, sorted(files))
            self.assertCountEqual([item[1][0] for item in files], ["first.h", "c++/14/vector"])
            with patch.object(meta_headers, "_corpus", return_value=files):
                one = meta_headers.collect(10, 2, 1)
                self.assertEqual(one, meta_headers.collect(10, 2, 2))
                self.assertEqual([row["seed"] for row in one["rows"]], [10, 11])
                self.assertTrue(all(len(row["values"]) == 12 for row in one["rows"]))
                with self.assertRaises(ValueError):
                    meta_headers.collect(10, 3, 2)
