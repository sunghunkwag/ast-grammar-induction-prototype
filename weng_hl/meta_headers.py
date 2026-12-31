"""Measure the twelve DEFLATE actions on GNU C and C++ headers.

From the repository root run

    python3 -m weng_hl.meta_headers --seed 1783000 --count 192 --output headers.json
    python3 -m weng_hl.meta_headers --internal --seed 1983000 --count 192 --output internal.json

This selects the first distinct files in SHA-256 order. Seeds label the rows.
Exact reproduction requires the same glibc and libstdc++ 14 headers under
/usr/include and the same zlib runtime. Compare the recorded file digests
before comparing compression sizes across installations.
"""

import argparse
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
from pathlib import Path
import sys
import zlib

from .meta_compression import CONFIGS, _measure


INTERNAL_DIRS = ("bits", "ext", "debug")


def _corpus(root, internal=False):
    """Use the public headers or a separate set of C++ implementation files."""
    cxx = root / "c++" / "14"
    locations = (
        (root, (".h",), b"This file is part of the GNU C Library"),
        (cxx, ("", ".h"), b"GNU ISO C++ Library"),
    )
    if internal:
        locations = tuple((cxx / name, (".h", ".tcc"), b"GNU ISO C++ Library")
                          for name in INTERNAL_DIRS)
    if any(p.is_symlink() for p in (root, cxx.parent, cxx, *(x[0] for x in locations))):
        raise ValueError("Header directories must not be symlinks")
    unique = {}
    for directory, suffixes, marker in locations:
        for path in sorted(directory.iterdir()):
            if path.suffix not in suffixes or path.is_symlink() or not path.is_file():
                continue
            data = path.read_bytes()
            if len(data) >= 512 and marker in data[:2048]:
                name = path.relative_to(root).as_posix()
                unique.setdefault(sha256(data).hexdigest(), (name, data))
    return sorted(unique.items())


def collect(seed, count, workers, internal=False):
    if seed < 0 or count < 1 or not 1 <= workers <= 32:
        raise ValueError("Use a nonnegative seed, positive count and 1 to 32 workers")
    corpus = _corpus(Path("/usr/include"), internal=internal)
    if count > len(corpus):
        raise ValueError(f"Only {len(corpus)} distinct headers available")
    with ThreadPoolExecutor(max_workers=workers) as pool:
        rows = list(pool.map(_measure, enumerate(corpus[:count], seed)))
    name = ("libstdc++ 14 implementation headers" if internal else "GNU C and libstdc++ 14 headers")
    result = dict(domain="compression", corpus=name,
                  python=sys.version.split()[0], zlib=zlib.ZLIB_RUNTIME_VERSION,
                  corpus_size=len(corpus), rows=rows,
                  actions=[f"level={level},strategy=Z_{strategy},wbits={-bits}"
                           for level, strategy, bits in CONFIGS])
    if internal:
        result["selection"] = dict(root="/usr/include/c++/14", directories=list(INTERNAL_DIRS),
                                   suffixes=[".h", ".tcc"], min_bytes=512, order="sha256",
                                   marker="GNU ISO C++ Library", prefix_bytes=2048)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=1783000)
    parser.add_argument("--count", type=int, default=192)
    parser.add_argument("--workers", type=int, default=2)
    parser.add_argument("--internal", action="store_true",
                        help="Use libstdc++ 14 implementation headers in bits, ext and debug")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = collect(args.seed, args.count, args.workers, internal=args.internal)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(f"Verified {len(result['rows'])} headers across {len(CONFIGS)} DEFLATE configurations")


if __name__ == "__main__":
    main()
