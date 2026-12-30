"""Cross-platform per-build advisory lock; OS releases it even on crash."""
from contextlib import contextmanager
from pathlib import Path
import os

@contextmanager
def locked(folder):
    path=Path(folder)/'.lock'
    with open(path,'a+b') as f:
        if os.name=='nt':
            import msvcrt
            f.seek(0,2)
            if f.tell()==0:f.write(b'0');f.flush()
            f.seek(0)
            try:msvcrt.locking(f.fileno(),msvcrt.LK_NBLCK,1)
            except OSError as e:raise RuntimeError('Dự án đang render ở tiến trình khác') from e
            try:yield
            finally:
                f.seek(0);msvcrt.locking(f.fileno(),msvcrt.LK_UNLCK,1)
        else:
            import fcntl
            try:fcntl.flock(f.fileno(),fcntl.LOCK_EX|fcntl.LOCK_NB)
            except BlockingIOError as e:raise RuntimeError('Dự án đang render ở tiến trình khác') from e
            try:yield
            finally:fcntl.flock(f.fileno(),fcntl.LOCK_UN)
