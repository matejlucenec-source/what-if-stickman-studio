"""Frames from all processors, in order, with a brake: pool.imap alone lets the workers run ahead of ffmpeg and a 5 min 60 fps
long then fills the 16 GB of the GitHub machine, which dies without a message (happened twice to kat on 2026-12-25)."""
import threading
def frames(pool, fn, n, ahead=72):
    gate = threading.Semaphore(ahead)          # at most `ahead` finished pictures (about 450 MB in 1080p) wait in memory
    def ks():
        for k in range(n): gate.acquire(); yield k
    for f in pool.imap(fn, ks(), chunksize=1): gate.release(); yield f
