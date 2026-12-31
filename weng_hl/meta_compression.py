"""Measure verified raw DEFLATE sizes on distinct Python standard library files."""

import argparse
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
from pathlib import Path
import sys
import sysconfig
import zlib


# Compression level, zlib strategy name, and log2 of the history window.
CONFIGS = (
    (1, "DEFAULT_STRATEGY", 10), (3, "DEFAULT_STRATEGY", 12),
    (5, "DEFAULT_STRATEGY", 14), (6, "DEFAULT_STRATEGY", 15),
    (9, "DEFAULT_STRATEGY", 13), (2, "FILTERED", 11),
    (5, "FILTERED", 13), (9, "FILTERED", 15),
    (3, "FIXED", 15), (8, "FIXED", 14),
    (6, "HUFFMAN_ONLY", 15), (6, "RLE", 15),
)


def _sources(folder: Path, top=True):
    """Restrict traversal to stdlib module names and regular Python packages."""
    for path in sorted(folder.iterdir()):
        if path.is_symlink() or (top and path.stem not in sys.stdlib_module_names):
            continue
        if path.suffix == ".py" and path.is_file():
            yield path
        elif path.is_dir() and (path / "__init__.py").is_file():
            yield from _sources(path, False)


def _corpus(root: Path):
    unique = {}
    for path in _sources(root):
        data = path.read_bytes()
        if len(data) >= 512:
            unique.setdefault(sha256(data).hexdigest(), (path.relative_to(root).as_posix(), data))
    # Digest order is deterministic and breaks alphabetical/package ordering.
    return sorted(unique.items())


def _measure(item):
    seed, (digest, (name, data)) = item
    sizes = []
    for level, strategy, bits in CONFIGS:
        encoder = zlib.compressobj(level, zlib.DEFLATED, -bits, 8, getattr(zlib, "Z_" + strategy))
        encoded = encoder.compress(data) + encoder.flush()
        if zlib.decompress(encoded, -bits) != data:
            raise RuntimeError(f"DEFLATE round trip failed on {name}")
        sizes.append(len(encoded))
    return dict(seed=seed, file=name, sha256=digest, original_bytes=len(data),
                compressed_bytes=sizes, values=[max(0.0, 1 - n / len(data)) for n in sizes])


def collect(root: Path | None, seeds: list[int], workers: int) -> dict:
    """Each seed indexes one file modulo the corpus size. Reject collisions."""
    stdlib = Path(sysconfig.get_path("stdlib")).resolve()
    if root is not None and root.resolve() != stdlib:
        raise ValueError("Use the current interpreter's standard library directory")
    if not seeds or min(seeds) < 0 or not 1 <= workers <= 32:
        raise ValueError("Use nonnegative seeds and 1 to 32 workers")
    corpus = _corpus(stdlib)
    if not corpus:
        raise ValueError("No standard library sources of at least 512 bytes")
    indices = [s % len(corpus) for s in seeds]
    if len(set(indices)) != len(seeds):
        raise ValueError("Seeds must select distinct standard library files")
    with ThreadPoolExecutor(max_workers=workers) as pool:
        rows = list(pool.map(_measure, ((s, corpus[i]) for s, i in zip(seeds, indices))))
    return dict(domain="compression", python=sys.version.split()[0],
                zlib=zlib.ZLIB_RUNTIME_VERSION, corpus_size=len(corpus),
                actions=[f"level={level},strategy=Z_{strategy},wbits={-bits}"
                         for level, strategy, bits in CONFIGS], rows=rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=493000)
    parser.add_argument("--count", type=int, default=384)
    parser.add_argument("--workers", type=int, default=2)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = collect(None, list(range(args.seed, args.seed + args.count)), args.workers)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(f"Verified {len(result['rows'])} files across {len(CONFIGS)} DEFLATE configurations")


if __name__ == "__main__":
    main()
