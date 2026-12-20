"""Torch-free measurement and saving helpers.

On this Windows machine a process that loads torch and CUDA commits about
1.2 GB of virtual memory (2.4 GB if numpy's OpenBLAS starts one buffer per CPU
thread, which run.py prevents with OPENBLAS_NUM_THREADS=1), and on Windows
(WDDM) every byte of GPU memory a process reserves is charged to the system
commit as well. Processes that do not need the GPU (the driver, metric
computation, the system monitor) therefore use only this module, never torch.
"""
from __future__ import annotations

import json
import os
import sys
import threading
import time
import traceback
from pathlib import Path

MB = 1024 ** 2


# ---------------------------------------------------------------- saving
def atomic_write_json(path: Path, obj) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=2)
    os.replace(tmp, path)


def atomic_save_npz(path: Path, **arrays) -> None:
    import numpy as np  # imported here so the monitor and driver stay numpy-free

    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp.npz")
    np.savez(tmp, **arrays)
    os.replace(tmp, path)


def atomic_save_npy(path: Path, array) -> None:
    import numpy as np

    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp.npy")
    np.save(tmp, array)
    os.replace(tmp, path)


# ---------------------------------------------------------------- memory
if sys.platform == "win32":
    import ctypes
    from ctypes import wintypes

    class _ProcessCounters(ctypes.Structure):
        _fields_ = [
            ("cb", wintypes.DWORD), ("PageFaultCount", wintypes.DWORD),
            ("PeakWorkingSetSize", ctypes.c_size_t), ("WorkingSetSize", ctypes.c_size_t),
            ("QuotaPeakPagedPoolUsage", ctypes.c_size_t), ("QuotaPagedPoolUsage", ctypes.c_size_t),
            ("QuotaPeakNonPagedPoolUsage", ctypes.c_size_t), ("QuotaNonPagedPoolUsage", ctypes.c_size_t),
            ("PagefileUsage", ctypes.c_size_t), ("PeakPagefileUsage", ctypes.c_size_t),
        ]

    class _PerformanceInfo(ctypes.Structure):
        _fields_ = [
            ("cb", wintypes.DWORD), ("CommitTotal", ctypes.c_size_t), ("CommitLimit", ctypes.c_size_t),
            ("CommitPeak", ctypes.c_size_t), ("PhysicalTotal", ctypes.c_size_t),
            ("PhysicalAvailable", ctypes.c_size_t), ("SystemCache", ctypes.c_size_t),
            ("KernelTotal", ctypes.c_size_t), ("KernelPaged", ctypes.c_size_t),
            ("KernelNonpaged", ctypes.c_size_t), ("PageSize", ctypes.c_size_t),
            ("HandleCount", wintypes.DWORD), ("ProcessCount", wintypes.DWORD), ("ThreadCount", wintypes.DWORD),
        ]

    _kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    _psapi = ctypes.WinDLL("psapi", use_last_error=True)
    _kernel32.GetCurrentProcess.restype = wintypes.HANDLE
    _psapi.GetProcessMemoryInfo.argtypes = [wintypes.HANDLE, ctypes.POINTER(_ProcessCounters), wintypes.DWORD]
    _psapi.GetProcessMemoryInfo.restype = wintypes.BOOL
    _psapi.GetPerformanceInfo.argtypes = [ctypes.POINTER(_PerformanceInfo), wintypes.DWORD]
    _psapi.GetPerformanceInfo.restype = wintypes.BOOL

    def process_memory() -> dict:
        """This process: working set (resident RAM) and private bytes (its commit), in bytes."""
        c = _ProcessCounters()
        c.cb = ctypes.sizeof(c)
        if not _psapi.GetProcessMemoryInfo(_kernel32.GetCurrentProcess(), ctypes.byref(c), c.cb):
            raise ctypes.WinError(ctypes.get_last_error())
        return {"rss": c.WorkingSetSize, "peak_rss": c.PeakWorkingSetSize,
                "private": c.PagefileUsage, "peak_private": c.PeakPagefileUsage}

    def system_memory() -> dict:
        """Whole machine, bytes: physical RAM and the commit charge (RAM + page file)."""
        p = _PerformanceInfo()
        p.cb = ctypes.sizeof(p)
        if not _psapi.GetPerformanceInfo(ctypes.byref(p), p.cb):
            raise ctypes.WinError(ctypes.get_last_error())
        page = p.PageSize
        return {"total": p.PhysicalTotal * page, "available": p.PhysicalAvailable * page,
                "commit_limit": p.CommitLimit * page, "commit_total": p.CommitTotal * page,
                "commit_available": (p.CommitLimit - p.CommitTotal) * page}
else:
    import resource

    def process_memory() -> dict:
        with open("/proc/self/statm") as f:
            rss = int(f.read().split()[1]) * os.sysconf("SC_PAGE_SIZE")
        peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * 1024
        return {"rss": rss, "peak_rss": peak, "private": rss, "peak_private": peak}

    def system_memory() -> dict:
        info = {}
        with open("/proc/meminfo") as f:
            for line in f:
                key, value = line.split(":", 1)
                info[key] = int(value.split()[0]) * 1024
        limit, used = info.get("CommitLimit", 0), info.get("Committed_AS", 0)
        return {"total": info["MemTotal"], "available": info.get("MemAvailable", info["MemFree"]),
                "commit_limit": limit, "commit_total": used, "commit_available": limit - used}


class MemorySampler:
    """Peak resident RAM and commit of this process, and the lowest free RAM and
    free commit of the machine, sampled every `interval` seconds."""

    def __init__(self, interval: float = 0.05):
        self.interval = interval

    def _sample(self):
        p, s = process_memory(), system_memory()
        self.peak_rss = max(self.peak_rss, p["rss"])
        self.peak_private = max(self.peak_private, p["private"])
        self.min_available = min(self.min_available, s["available"])
        self.min_commit_available = min(self.min_commit_available, s["commit_available"])

    def _loop(self):
        while not self._stop.wait(self.interval):
            self._sample()

    def __enter__(self):
        self.peak_rss = self.peak_private = 0
        self.min_available = self.min_commit_available = float("inf")
        self._sample()
        self._stop = threading.Event()
        self._thread = threading.Thread(target=self._loop, daemon=True)
        self._thread.start()
        self._t0 = time.perf_counter()
        return self

    def __exit__(self, *exc):
        self.seconds = time.perf_counter() - self._t0
        self._stop.set()
        self._thread.join()
        self._sample()
        return False

    def summary(self) -> dict:
        return {"seconds": round(self.seconds, 3),
                "ram_peak_mb": round(self.peak_rss / MB, 1),
                "commit_peak_mb": round(self.peak_private / MB, 1),
                "system_ram_available_min_mb": round(self.min_available / MB, 1),
                "system_commit_available_min_mb": round(self.min_commit_available / MB, 1)}


# ---------------------------------------------------------------- failures
# Messages of failures caused by memory. On Windows, when system commit runs out,
# CUDA libraries also fail with errors that do not mention memory: the trial's
# first attempt saw CUBLAS_STATUS_NOT_SUPPORTED and "CUDA error: unknown error"
# with only 1-1.4 GB of the 6 GB GPU in use.
_MEMORY_MARKERS = ("out of memory", "not enough memory", "unable to allocate", "alloc_failed",
                   "paging file is too small", "memory allocation failure",
                   "cuda error: unknown error", "cudaerrorunknown",
                   "cublas_status_not_supported", "cublas_status_not_initialized",
                   "cudnn_status_internal_error", "cudnn_status_not_initialized")
LOW_COMMIT_BYTES = 512 * MB  # a failure while less than this is free counts as a memory failure


def is_memory_message(text: str) -> bool:
    text = text.lower()
    return any(m in text for m in _MEMORY_MARKERS)


def is_memory_error(exc: BaseException) -> bool:
    return isinstance(exc, MemoryError) or is_memory_message(str(exc))


def failure_kind(memory_signature: bool, commit_available: int) -> str:
    return "memory" if memory_signature or commit_available < LOW_COMMIT_BYTES else "error"


def _memory_state() -> dict:
    p, s = process_memory(), system_memory()
    return {"process_mb": round(p["rss"] / MB, 1), "process_peak_mb": round(p["peak_rss"] / MB, 1),
            "process_commit_mb": round(p["private"] / MB, 1),
            "system_available_mb": round(s["available"] / MB, 1),
            "system_total_mb": round(s["total"] / MB, 1),
            "system_commit_available_mb": round(s["commit_available"] / MB, 1),
            "system_commit_limit_mb": round(s["commit_limit"] / MB, 1)}, s["commit_available"]


def write_failure(out_dir: Path, method: str, category: str, cfg: dict | None, phase: str,
                  exc: BaseException, gpu: dict | None = None) -> dict:
    """Write error.json for a failed job. Call from inside the except block."""
    ram, commit_free = _memory_state()
    rec = {"method": method, "category": category,
           "kind": failure_kind(is_memory_error(exc), commit_free), "phase": phase,
           "exception": type(exc).__name__, "message": str(exc)[:4000],
           "traceback": traceback.format_exc()[-8000:], "config": cfg, "gpu": gpu or {},
           "ram": ram, "time": time.strftime("%Y-%m-%d %H:%M:%S")}
    atomic_write_json(Path(out_dir) / "error.json", rec)
    return rec


def write_step_failure(out_dir: Path, method: str, category: str, cfg: dict | None, step: str,
                       exit_code: int, output_tail: list[str]) -> dict:
    """error.json for a step process that exited non-zero without recording its own
    failure: for example torch failing to load its CUDA libraries (WinError 1455),
    a SystemExit, or a native crash. Written by the driver."""
    ram, commit_free = _memory_state()
    tail = "".join(output_tail)[-8000:]
    rec = {"method": method, "category": category,
           "kind": failure_kind(is_memory_message(tail), commit_free), "phase": f"{step} process",
           "exception": f"exit code {exit_code}", "message": tail[-4000:], "traceback": tail,
           "config": cfg, "gpu": {}, "ram": ram, "recorded_by": "driver",
           "time": time.strftime("%Y-%m-%d %H:%M:%S")}
    atomic_write_json(Path(out_dir) / "error.json", rec)
    return rec
