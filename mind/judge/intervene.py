"""Zero target bytes are sent until the corresponding 12 scores arrive."""
from pathlib import Path
from struct import Struct

from judge.referee import Session
from judge.trust import TrustSession

_FORK = Struct("<cII")
_LEDGER = Struct("<4I")
BINARY = Path("build/intervene")


class Intervention(TrustSession):
    def __init__(self, seed, state, index, live):
        Session.__init__(self, BINARY, seed, 8, state)
        self._program_bits = 5504
        self.fresh = self.replay = 0
        self._write(_FORK.pack(b"F",index,live))

    def start(self, world):
        super().start(world)
        self.addresses = self._read(64).hex()

    def record(self, data, world):
        row = self.score(data,world,True)
        self._write(b"L")
        blocks,sampled,proposals,promoted = _LEDGER.unpack(self._read(_LEDGER.size))
        if blocks!=294 or sampled!=37 or row["steps"]!=51200 or promoted>35:
            self._fail("Mistimed intervention")
        return dict(sha=row["trace_sha256"],birth=self.addresses,proposals=proposals,
                    promoted=promoted,bits=row["rates"]["joint"]["raw_bits"],
                    prefix=row["packets"][:512],steps=row["steps"])
