"""All Git operations are confined to disposable repositories under build/."""
from hashlib import sha256
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch
import zlib

import checkpoint as cp


class CheckpointTests(unittest.TestCase):
    def setUp(self):
        build = Path(__file__).resolve().parents[1] / "build"
        build.mkdir(exist_ok=True)
        tmp = tempfile.TemporaryDirectory(dir=build)
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.state = self.root / "latest.state"

    def test_compression_backup_and_corruption(self):
        data = b"\xff\x00" * 1024
        meta = {"counter": 9, "worlds": ["one", "two"]}
        cp.save(self.state, data, meta)
        self.assertLess(self.state.stat().st_size, len(data))
        cp.save(self.state, b"next", {"counter": 10})
        self.assertEqual(cp.load(self.state), (b"next", {"counter": 10}))
        self.assertEqual(cp.load(self.root / "latest.state.bak"), (data, meta))
        blob = self.state.read_bytes()
        for bad in (blob[:-1], blob + b"!", blob[:20] + b"?" + blob[21:]):
            self.state.write_bytes(bad)
            with self.assertRaises(ValueError):
                cp.load(self.state)

    def test_limits_and_interrupted_save(self):
        cp.save(self.state, b"initial", {})
        with patch.object(cp.os, "replace", side_effect=OSError("interrupted")):
            with self.assertRaises(OSError):
                cp.save(self.state, b"not committed", {}, backup=False)
        self.assertEqual(cp.load(self.state), (b"initial", {}))
        self.assertEqual(list(self.root.iterdir()), [self.state])
        with self.assertRaises(ValueError):
            cp.save(self.state, bytes(cp.MAX_STATE + 1), {})
        with self.assertRaises(ValueError):
            cp.save(self.state, b"x", {"value": float("nan")})
        # An otherwise well-formed envelope may lie about decompressed length.
        body = cp._HEADER.pack(cp._MAGIC, 2, 1) + zlib.compress(b"{}" + bytes(10000))
        self.state.write_bytes(body + sha256(body).digest())
        with self.assertRaises(ValueError):
            cp.load(self.state)

    def _setup_repos(self):
        work = self.root / "checkout"
        remote = self.root / "remote.git"
        subprocess.run(["git", "init", "--quiet", "--bare", str(remote)], check=True)
        subprocess.run(["git", "init", "--quiet", str(work)], check=True)
        home = patch.object(cp, "_HOME", work)
        home.start()
        self.addCleanup(home.stop)
        cp._git(work, "remote", "add", "origin", str(remote))
        cp._git(work, "commit", "--no-gpg-sign", "--allow-empty", "-qm", "Fixture")
        cp._git(work, "push", "origin", "HEAD:refs/heads/unrelated")
        (work / "staged").write_bytes(b"must remain staged")
        cp._git(work, "add", "staged")
        cp.save(self.state, b"first", {"offset": 1})
        return work, remote

    def test_restore_both_replacements_and_preserve_refs(self):
        work, remote = self._setup_repos()
        refs = cp._git(work, "show-ref")
        index = (work / ".git/index").read_bytes()
        origin = cp._git(remote, "rev-parse", "refs/heads/unrelated")
        with self.assertRaises(FileNotFoundError):
            cp.fetch(self.root / "missing")
        for i in range(2):
            cp.save(self.state, bytes([i]), {"step": i})
            tip = cp.publish(self.state)
            self.assertEqual(cp._git(remote, "rev-list", "--count", cp._REF), b"1\n")
            self.assertEqual(cp._git(remote, "ls-tree", "--name-only", cp._REF),
                             b"STATE.txt\nlatest.ckpt\n")
            text = cp._git(remote, "show", cp._REF + ":STATE.txt")
            self.assertIn(b"revision " + origin, text)
            dest = self.root / f"restored-{i}"
            self.assertEqual(cp.fetch(dest), tip)
            self.assertEqual(cp.load(dest), (bytes([i]), {"step": i}))
            with self.assertRaises(FileExistsError):
                cp.fetch(dest)
        self.assertEqual(cp._git(work, "show-ref"), refs)
        self.assertEqual((work / ".git/index").read_bytes(), index)
        self.assertEqual(cp._git(remote, "rev-parse", "refs/heads/unrelated"), origin)

    def test_refuse_unknown_history_identity_paths_and_manifest(self):
        _, repo = self._setup_repos()
        valid = cp.publish(self.state)
        tree = cp._git(repo, "rev-parse", valid + "^{tree}").decode().strip()
        parented = cp._git(repo, "commit-tree", tree, "-p", valid, data=cp._MESSAGE)
        with patch.object(cp, "_NAME", "Other writer"):
            foreign = cp._git(repo, "commit-tree", tree, data=cp._MESSAGE)
        listing = cp._git(repo, "ls-tree", tree)
        extra = listing.replace(b"STATE.txt", b"unexpected.txt")
        blob = cp._git(repo, "hash-object", "-w", "--stdin", data=b"invalid\n").strip()
        wrong = listing.replace(listing.split()[2], blob)
        tips = [parented, foreign]
        for entries in (extra, wrong):
            bad = cp._git(repo, "mktree", data=entries).decode().strip()
            tips.append(cp._git(repo, "commit-tree", bad, data=cp._MESSAGE))
        for tip in tips:
            cp._git(repo, "update-ref", cp._REF, tip.decode().strip())
            with self.assertRaises(ValueError):
                cp.publish(self.state)
            with self.assertRaises(ValueError):
                cp.fetch(self.root / "restore")
            self.assertFalse((self.root / "restore").exists())
            self.assertEqual(cp._git(repo, "rev-parse", cp._REF), tip)

    def test_competing_writer_cannot_be_overwritten(self):
        _, repo = self._setup_repos()
        old = cp.publish(self.state)
        cp.save(self.state, b"new", {"step": 2})
        other = cp._git(repo, "rev-parse", "refs/heads/unrelated").decode().strip()
        git = cp._git

        def race(folder, *args, **kw):
            if args[0] == "push":
                self.assertIn(f"--force-with-lease={cp._REF}:{old}", args)
                git(repo, "update-ref", cp._REF, other)
            return git(folder, *args, **kw)

        with patch.object(cp, "_git", side_effect=race):
            with self.assertRaisesRegex(RuntimeError, "push failed"):
                cp.publish(self.state)
        self.assertEqual(git(repo, "rev-parse", cp._REF).decode().strip(), other)


if __name__ == "__main__":
    unittest.main()
