"""Verify an external checkout before compiling or interpreting upstream files."""

import hashlib
from pathlib import Path

REVISION = "bbf62bc062c414a93d293769867ca0a9adfae2ae"
UPSTREAM = "https://github.com/Trinkle23897/beating-neural-nets"
HASHES = {
    "go/board.h": "1bcdb81738102f4b15ec5cb42c597f22e78003364fb07800d44dacc39b9bde0f",
    "go/api.h": "05515ef8fa9646a642095123498b02d7226f012b07de6586a2caffadb94d069f",
    "go/6.3/selected/solution.h": "aa9800673b0643fc1445d5a0c08f0c16034bdacd94a379f6cbc08d6b27244aa6",
    "go/6.3/selected/policy.bin": "ea883da4839bded3da23e964e229970afcbc8655b65bc8b75e21fef4a2d73bec",
    "unitree/365b.py": "03f54aafa3c4c2de609832a572a0e46242929403bbbad74af00d6ce09f8cab3b",
    "unitree/365b-thick.py": "856e02999b8ace66e52a9cb970f21fcc03d5f7cbc7e811b0c8d4696e3ff6c19e",
    "unitree/eval.py": "9130a1f182bdc7e12cc4635c536236ebbe925ad14209e1d6a874ff2af6d86205",
    "unitree/scene.npz": "04d32013c179d2f3272e0d4bb07e473465a25f9193ab30be94ae449903fd22cc",
}


def read_verified(root: Path, relative: str) -> bytes:
    expected = HASHES[relative]
    data = (root / relative).read_bytes()
    if data.startswith(b"version https://git-lfs.github.com/spec/"):
        raise ValueError(f"{relative} is a pointer. Run git lfs pull -I {relative}")
    if hashlib.sha256(data).hexdigest() != expected:
        raise ValueError(f"Digest mismatch for {relative}. Use upstream {REVISION}.")
    return data
