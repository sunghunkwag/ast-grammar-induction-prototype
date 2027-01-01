"""Bounded learner snapshots and a single, leased Git publication ref.

Only the trusted driver calls this module. The learner receives raw bytes
through pipes. The envelope contains JSON and bytes, never executable objects.
"""
from contextlib import contextmanager
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import struct
import subprocess
import tempfile
import zlib


MAX_STATE = 16 << 20
MAX_META = 4 << 20
MAX_FILE = MAX_STATE + MAX_META + (1 << 20)
_HEADER = struct.Struct(">8sII")
_MAGIC = b"MINDST01"
_HOME = Path(__file__).resolve().parent
_REF = "refs/heads/mind/live-state"
_NAME = "Intelligence Research Project"
_EMAIL = "research@intelligence-research.invalid"
_MESSAGE = b"Replace live state checkpoint\n"


def _metadata(meta):
    if not isinstance(meta, dict):
        raise ValueError("Checkpoint metadata must be a JSON object")
    data = json.dumps(meta, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()
    if len(data) > MAX_META:
        raise ValueError("Checkpoint metadata exceeds 4 MiB")
    return data


def _decode(blob):
    if not (_HEADER.size + 32 < len(blob) <= MAX_FILE):
        raise ValueError("Invalid checkpoint size")
    magic, n, size = _HEADER.unpack_from(blob)
    if magic != _MAGIC or n > MAX_META or size > MAX_STATE:
        raise ValueError("Invalid checkpoint header")
    if sha256(blob[:-32]).digest() != blob[-32:]:
        raise ValueError("Checkpoint checksum mismatch")
    stream = zlib.decompressobj()
    try:
        raw = stream.decompress(blob[_HEADER.size:-32], n + size + 1)
    except zlib.error as exc:
        raise ValueError("Invalid compressed checkpoint") from exc
    if len(raw) != n + size or not stream.eof or stream.unused_data or stream.unconsumed_tail:
        raise ValueError("Invalid compressed checkpoint length")
    meta = json.loads(raw[:n])
    if _metadata(meta) != raw[:n]:
        raise ValueError("Noncanonical metadata")
    return raw[n:], meta


def _read(path):
    with Path(path).open("rb") as handle:
        blob = handle.read(MAX_FILE + 1)
    if len(blob) > MAX_FILE:
        raise ValueError("Oversized checkpoint")
    return blob


def _atomic(path, blob, replace=True):
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, name = tempfile.mkstemp(dir=path.parent, prefix=".checkpoint-")
    tmp = Path(name)
    try:
        with os.fdopen(fd, "wb") as out:
            out.write(blob)
            out.flush()
            os.fsync(out.fileno())
        if replace:
            os.replace(tmp, path)
        else:
            # link(2) provides atomic create-if-absent even under concurrent restore.
            os.link(tmp, path)
            tmp.unlink()
        directory = os.open(path.parent, os.O_RDONLY | os.O_DIRECTORY)
        try:
            os.fsync(directory)
        finally:
            os.close(directory)
    finally:
        tmp.unlink(missing_ok=True)


def save(path: Path, state: bytes, meta: dict, *, backup=True):
    """Install an envelope, retaining the previous verified version at <path>.bak."""
    if not isinstance(state, bytes) or len(state) > MAX_STATE:
        raise ValueError("Expected at most 16 MiB of learner bytes")
    path = Path(path)
    header = _metadata(meta)
    body = _HEADER.pack(_MAGIC, len(header), len(state)) + zlib.compress(header + state, 3)
    blob = body + sha256(body).digest()
    if backup and path.exists():
        old = _read(path)
        _decode(old)
        _atomic(path.with_name(path.name + ".bak"), old)
    _atomic(path, blob)


def load(path: Path) -> tuple[bytes, dict]:
    """Check exactly this file. Recovery from a backup must be explicit."""
    return _decode(_read(path))


def _git(folder, *args, data=None):
    env = os.environ.copy()
    for key in ("GIT_DIR", "GIT_COMMON_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE",
                "GIT_OBJECT_DIRECTORY", "GIT_ALTERNATE_OBJECT_DIRECTORIES", "GIT_NAMESPACE",
                "GIT_AUTHOR_DATE", "GIT_COMMITTER_DATE"):
        env.pop(key, None)
    env.update(GIT_AUTHOR_NAME=_NAME, GIT_AUTHOR_EMAIL=_EMAIL, GIT_COMMITTER_NAME=_NAME,
               GIT_COMMITTER_EMAIL=_EMAIL, GIT_TERMINAL_PROMPT="0")
    result = subprocess.run(["git", "--no-replace-objects", *args], cwd=folder,
                            input=data if data is not None else b"", capture_output=True,
                            timeout=180, env=env)
    if result.returncode:
        # Do not echo an authenticated URL to log files.
        raise RuntimeError(f"Git {args[0]} failed (exit {result.returncode})")
    return result.stdout


@contextmanager
def _isolated():
    """Use a disposable object database so neither index nor local refs move."""
    revision = _git(_HOME, "rev-parse", "--verify", "HEAD^{commit}").strip().decode("ascii")
    urls = _git(_HOME, "remote", "get-url", "--all", "origin").decode().splitlines()
    push = _git(_HOME, "remote", "get-url", "--push", "--all", "origin").decode().splitlines()
    if len(urls) != 1 or urls != push or not urls[0] or urls[0].startswith("-"):
        raise ValueError("Expected a single matching origin URL for read and write")
    url = urls[0]
    if ":" not in url and not Path(url).is_absolute():
        root = Path(_git(_HOME, "rev-parse", "--show-toplevel").decode().strip())
        url = str((root / url).resolve())
    build = _HOME / "build"
    build.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=build) as d:
        fmt = "sha256" if len(revision) == 64 else "sha1"
        _git(d, "init", "--quiet", "--bare", "--object-format=" + fmt)
        _git(d, "remote", "add", "origin", url)
        yield d, revision


def _object(repo, oid, kind, limit):
    size = int(_git(repo, "cat-file", "-s", oid))
    if not 0 <= size <= limit:
        raise ValueError("Oversized object on the live-state ref")
    return _git(repo, "cat-file", kind, oid)


def _remote(repo, revision):
    line = _git(repo, "ls-remote", "--refs", "origin", _REF)
    if not line:
        return "", None
    oid = rb"[0-9a-f]{%d}" % len(revision)
    match = re.fullmatch(rb"(" + oid + rb")\t" + _REF.encode() + rb"\n", line)
    if not match:
        raise ValueError("Unexpected live-state ref response")
    tip = match.group(1).decode()
    _git(repo, "fetch", "--depth=1", "--no-tags", "--no-write-fetch-head",
         "--no-recurse-submodules", "--refmap=", "origin", _REF)
    # Parse the actual object, including parent lines hidden by shallow fetch.
    commit = _object(repo, tip, "commit", 1024)
    who = re.escape(f"{_NAME} <{_EMAIL}>".encode()) + rb" [0-9]+ [+-][0-9]{4}\n"
    if not re.fullmatch(rb"tree " + oid + rb"\nauthor " + who + rb"committer " +
                        who + rb"\n" + re.escape(_MESSAGE), commit):
        raise ValueError("Refusing foreign identity, history or message on live-state")
    _object(repo, tip + "^{tree}", "tree", 512)
    listing = _git(repo, "ls-tree", "-z", tip)
    tree = re.fullmatch(rb"100644 blob (" + oid + rb")\tSTATE\.txt\x00" +
                        rb"100644 blob (" + oid + rb")\tlatest\.ckpt\x00", listing)
    if not tree:
        raise ValueError("Refusing unexpected files or modes on live-state")
    text = _object(repo, tree.group(1).decode(), "blob", 256)
    blob = _object(repo, tree.group(2).decode(), "blob", MAX_FILE)
    if not re.fullmatch(rb"sha256 " + sha256(blob).hexdigest().encode() +
                        rb"\nrevision " + oid + rb"\n", text):
        raise ValueError("Live-state manifest does not match the envelope")
    _decode(blob)
    return tip, blob


def publish(path: Path) -> str:
    """Replace only the inspected tip, or create the ref only if still absent."""
    blob = _read(path)
    _decode(blob)
    with _isolated() as (repo, revision):
        old, _ = _remote(repo, revision)
        text = f"sha256 {sha256(blob).hexdigest()}\nrevision {revision}\n".encode()
        entries = []
        for name, data in (("STATE.txt", text), ("latest.ckpt", blob)):
            obj = _git(repo, "hash-object", "-w", "--stdin", data=data).strip().decode()
            entries.append(f"100644 blob {obj}\t{name}\n")
        tree = _git(repo, "mktree", data="".join(entries).encode()).strip().decode()
        tip = _git(repo, "commit-tree", "--no-gpg-sign", tree, data=_MESSAGE).strip().decode()
        _git(repo, "push", "--no-follow-tags", "--recurse-submodules=no",
             f"--force-with-lease={_REF}:{old}", "origin", f"{tip}:{_REF}")
        return tip


def fetch(path: Path) -> str:
    """Restore the verified remote envelope without replacing any local file."""
    path = Path(path)
    if os.path.lexists(path):
        raise FileExistsError(path)
    with _isolated() as (repo, revision):
        tip, blob = _remote(repo, revision)
        if not tip:
            raise FileNotFoundError(_REF)
        _atomic(path, blob, replace=False)
        return tip
