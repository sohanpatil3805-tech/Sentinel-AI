"""System monitor, started by run.py for the length of a run: every second it
appends GPU memory and utilisation (nvidia-smi) and system RAM and commit to a
CSV. It imports neither torch nor numpy. It stops when its stdin closes, which
happens when run.py finishes or dies.

    python -m src.sysmon results/system_trace.csv
"""
from __future__ import annotations

import subprocess
import sys
import threading
import time
from pathlib import Path

from .monitor import MB, system_memory

HEADER = "timestamp,gpu_used_mib,gpu_util_pct,ram_available_mb,commit_used_mb,commit_limit_mb\n"
_NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)


def gpu_sample() -> tuple[str, str]:
    try:
        r = subprocess.run(["nvidia-smi", "--query-gpu=memory.used,utilization.gpu",
                            "--format=csv,noheader,nounits"], capture_output=True, text=True,
                           timeout=10, creationflags=_NO_WINDOW)
        used, util = (x.strip() for x in r.stdout.strip().splitlines()[0].split(","))
        return used, util
    except Exception:
        return "", ""


def _wait_for_eof(stop: threading.Event) -> None:
    try:
        for _ in sys.stdin:
            pass
    finally:
        stop.set()


def main(out: str, interval: float = 1.0) -> None:
    path = Path(out)
    path.parent.mkdir(parents=True, exist_ok=True)
    new = not path.exists()
    stop = threading.Event()
    threading.Thread(target=_wait_for_eof, args=(stop,), daemon=True).start()
    with open(path, "a", encoding="utf-8") as f:
        if new:
            f.write(HEADER)
        while not stop.is_set():
            t0 = time.time()
            used, util = gpu_sample()
            s = system_memory()
            f.write(f"{time.strftime('%Y-%m-%d %H:%M:%S')},{used},{util},{s['available'] / MB:.0f},"
                    f"{s['commit_total'] / MB:.0f},{s['commit_limit'] / MB:.0f}\n")
            f.flush()
            stop.wait(max(0.0, interval - (time.time() - t0)))


if __name__ == "__main__":
    main(sys.argv[1])
