"""Stop only the driver holding this worktree's exclusive lock."""
import fcntl
import os
from pathlib import Path
import signal


def stop():
    lock = Path("local/comparison.lock")
    if not lock.is_file():
        return
    with lock.open() as fd:
        try:
            fcntl.flock(fd,fcntl.LOCK_EX | fcntl.LOCK_NB)
            return
        except BlockingIOError:
            pass
        pid=int(fd.read())
        root=Path(f"/proc/{pid}")
        handle=os.pidfd_open(pid)
        try:
            args=(root/"cmdline").read_bytes().split(b"\0")
            if ((root/"cwd").resolve()!=Path.cwd() or
                (b"fusion.run" not in args and b"fusion.screen" not in args and b"birth.screen" not in args and b"lens.screen" not in args and b"lens.run" not in args and b"trust.run" not in args and b"trust.screen" not in args and b"hiring.run" not in args and b"judge.foreign" not in args and b"judge.reallocate" not in args and
                 not any(Path(os.fsdecode(a)).name in ("compare.py","lifetime.py") for a in args))):
                raise RuntimeError("Driver identity mismatch")
            signal.pidfd_send_signal(handle, signal.SIGTERM)
        finally:
            os.close(handle)


if __name__=="__main__":
    stop()
