"""External prequential bit scorer for the native, separately sandboxed learner.

Only the current context ID and already scored bits cross the boundary. Neither
the length nor the content of any future observation is sent to the learner.
"""
from __future__ import annotations

import math
import os
from pathlib import Path
import signal
from struct import Struct
import subprocess
import threading


MAGIC = 0x4D494E44
MAX_STATE = 16 * 1024 * 1024
WALL_SECONDS = 300
_U16, _U32, _HELLO, _ACK = (Struct(fmt) for fmt in ("<H", "<I", "<IIII", "<II"))
_BITS = tuple(tuple((x >> k) & 1 for k in range(7, -1, -1)) for x in range(256))
_LOSS = (math.inf,) + tuple(16 - math.log2(q) for q in range(1, 65536))


class ProtocolError(RuntimeError):
    """Raised when the child does not honor the read/write protocol."""


def _check(value, limit, name):
    if type(value) is not int or not 0 <= value < limit:
        raise ValueError(f"Invalid {name}")


class Session:
    """One learner subprocess, bounded by one wall-clock deadline including idle time."""

    def __init__(self, binary: Path, seed: int, width: int, state: bytes = b""):
        _check(seed, 1 << 32, "seed")
        _check(width, 17, "width")
        if not width or not isinstance(state, bytes) or len(state) > MAX_STATE:
            raise ValueError("Invalid width or snapshot")
        self.width = width
        self._program_bits = 128 * width
        self._step_count = 2 * width
        self._step_wire = _U32.pack(self._step_count)
        self._started = bool(state)
        self._configured = bool(state)
        self._pending = False
        self._closed = False
        self._expired = False
        self._proc = subprocess.Popen(
            [str(Path(binary).resolve(strict=True))], env={}, cwd="/", close_fds=True,
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
            bufsize=0, start_new_session=True,
        )
        self._input = self._proc.stdin.fileno()
        self._output = self._proc.stdout.fileno()
        # A child that stops consuming input can stall a large restore as easily
        # as it can stall a prediction. The timer covers both kinds of blocking I/O.
        self._timer = threading.Timer(WALL_SECONDS, self._expire)
        self._timer.daemon = True
        self._timer.start()
        try:
            self._write(_HELLO.pack(MAGIC, seed, width, len(state)))
            if state:
                self._write(state)
            magic, size = _ACK.unpack(self._read(_ACK.size))
            if magic != MAGIC or not 0 < size <= MAX_STATE or (state and len(state) != size):
                self._fail("Invalid handshake or snapshot size")
            self.state_size = size
        except BaseException:
            self._dispose()
            raise

    def __enter__(self):
        return self

    def __exit__(self, typ, value, tb):
        if typ is None:
            self.close()
        else:
            self._dispose()

    def _kill(self):
        if self._proc.poll() is None:
            try:
                os.killpg(self._proc.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass

    def _expire(self):
        self._expired = True
        self._kill()
        self._proc.wait()

    def _dispose(self):
        if not self._closed:
            self._timer.cancel()
            self._closed = True
            self._kill()
            self._proc.wait()
            self._proc.stdin.close()
            self._proc.stdout.close()

    def _fail(self, message):
        self._dispose()
        if self._expired:
            raise TimeoutError("Learner exceeded its wall-clock limit")
        raise ProtocolError(message)

    def _write(self, data):
        if self._closed or self._expired:
            self._fail("Closed session")
        try:
            n = os.write(self._input, data)
            while n < len(data):
                n += os.write(self._input, memoryview(data)[n:])
        except OSError:
            self._fail("Learner input pipe closed")

    def _read(self, length):
        first = os.read(self._output, length)
        if len(first) == length:
            return first
        if not first:
            self._fail("Truncated learner response")
        out = bytearray(length)
        out[:len(first)] = first
        view = memoryview(out)
        offset = len(first)
        while offset < length:
            n = os.readv(self._output, [view[offset:]])
            if not n:
                self._fail("Truncated learner response")
            offset += n
        return bytes(out)

    def close(self):
        if self._closed:
            return
        try:
            self._write(b"Q")
            self._proc.stdin.close()
            if self._proc.wait() or self._expired:
                self._fail("Unclean learner termination")
        finally:
            self._dispose()

    def configure(self, mode: int):
        _check(mode, 3, "transfer mode")
        if self._configured or self._started:
            raise ProtocolError("Configure only once, before starting a fresh learner")
        self._write(b"C" + _U32.pack(mode))
        self._configured = True

    def start(self, world: int):
        _check(world, 48, "world")
        if self._pending:
            raise ProtocolError("Unobserved prediction")
        self._write(b"W" + _U32.pack(world))
        if _U32.unpack(self._read(4))[0] != self._program_bits:
            self._fail("Incorrect program-bit count")
        self._started = True
        return self._program_bits

    def _probability(self):
        q = _U16.unpack(self._read(2))[0]
        if not q:
            self._fail("Invalid probability")
        return q

    def predict(self):
        if not self._started or self._pending:
            raise ProtocolError("Prediction requires a ready context")
        self._write(b"P")
        self._pending = True
        return self._probability()

    def observe(self, bit: int):
        _check(bit, 2, "bit")
        if not self._pending:
            raise ProtocolError("Observe only after a prediction")
        self._write(b"1" if bit else b"0")
        if self._read(4) != self._step_wire:
            self._fail("Incorrect neuron-step count")
        self._pending = False
        return self._step_count

    def snapshot(self):
        if self._pending:
            raise ProtocolError("A snapshot requires a complete observation")
        self._write(b"S")
        return self._read(self.state_size)

    def score(self, data: bytes, world: int, trace=False, *, pipelined=True):
        """Start a context, score MSB first, and charge one program plus all ticks.

        Only the previous reveal and a request for the *next* prediction can
        share a write. The next bit stays in this process until it is scored.
        """
        if not isinstance(data, bytes):
            raise TypeError("Expected bytes")
        program = self.start(world)
        probabilities = [] if trace else None
        remaining = 8 * len(data)

        def losses():
            nonlocal remaining
            if remaining and pipelined:
                q = self.predict()
            for x in data:
                for bit in _BITS[x]:
                    if not pipelined:
                        q = self.predict()
                    if trace:
                        probabilities.append(q)
                    yield _LOSS[q if bit else 65536 - q]
                    remaining -= 1
                    if pipelined and remaining:
                        self._write(b"1P" if bit else b"0P")
                        reply = self._read(6)
                        if reply[:4] != self._step_wire:
                            self._fail("Incorrect neuron-step count")
                        q = _U16.unpack_from(reply, 4)[0]
                        if not q:
                            self._fail("Invalid probability")
                    else:
                        self.observe(bit)

        raw = math.fsum(losses())
        steps = 8 * len(data) * self._step_count
        result = dict(raw_bits=raw, charged_bits=raw + program + steps / 65536,
                      program_bits=program, steps=steps, bytes=len(data))
        if trace:
            result["probs"] = probabilities
        return result
