"""External judge. A reveal is written only after every arm has been scored."""
from math import fsum
from pathlib import Path
from struct import Struct

from judge.referee import Session, ProtocolError, _BITS, _LOSS, _U32
from .report import ARMS, PREFIXES

_PRED = Struct("<9H")
_STAT = Struct("<8B8b4B7Q")
_AUDIT = ("rounds", "edits", "rewrites", "repairs", "rejected", "rescued", "broken")


class Client(Session):
    def __init__(self, seed, state=b"", *, variant="first"):
        binary = {"first": "steering", "pooled": "steering_pooled",
                  "rate": "steering_rate"}[variant]
        self.variant = variant
        super().__init__(Path("build") / binary, seed, 8, state)

    def configure(self, mode):
        raise ProtocolError("Native cross-context imports are disabled")

    def stats(self):
        if self._pending:
            raise ProtocolError("Pending prediction")
        self._write(b"A")
        stats = dict(lived=int.from_bytes(self._read(8), "little"))
        for name in ("full", "frozen", "ungated"):
            fields = _STAT.unpack(self._read(_STAT.size))
            stats[name] = dict(task=fields[:8], rule=fields[8:20],
                               **dict(zip(_AUDIT, fields[20:], strict=True)))
        if self.variant == "rate":
            stats["law"], = _U32.unpack(self._read(4))
        return stats

    def probe(self, data, world):
        if self._pending:
            raise ProtocolError("Pending prediction")
        saved = self._started
        self._write(b"R")
        result = self.score(data, world, trace=True)
        self._write(b"E")
        self._started = saved
        return tuple(result["probs"])

    def target(self, data, *, trace=False):
        if self._pending:
            raise ProtocolError("Pending prediction")
        if not isinstance(data, bytes) or not 0 < len(data) <= max(PREFIXES):
            raise ValueError("Use 1 to 200 bytes for a disposable recipient")
        self._write(b"T")
        budget, = _U32.unpack(self._read(4))
        totals = [[] for _ in ARMS]
        scores, path = {}, []
        self._write(b"P")
        size = len(data) * 8
        n = 0
        q = _PRED.unpack(self._read(_PRED.size))
        for x in data:
            for bit in _BITS[x]:
                if not all(q):
                    self._fail("Empty probability")
                if trace:
                    path.append(q)
                for values, p in zip(totals, q, strict=True):
                    values.append(_LOSS[p if bit else 65536 - p])
                n += 1
                if n in (200, 800, 1600):
                    for name, values in zip(ARMS, totals, strict=True):
                        scores[name, n // 8] = fsum(values)
                self._write((b"1" if bit else b"0") + (b"P" if n < size else b"E"))
                response = self._read(4 + (_PRED.size if n < size else 4))
                spent, = _U32.unpack_from(response)
                if spent != budget * n // 1600:
                    self._fail("Unmatched historical replay")
                if n < size:
                    q = _PRED.unpack_from(response, 4)
                elif _U32.unpack_from(response, 4)[0] != n:
                    self._fail("Recipient length mismatch")
        return path if trace else scores
