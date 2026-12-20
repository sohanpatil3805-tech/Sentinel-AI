"""Torch-side helpers: seeding, anomaly-map smoothing, checkpoint saving, and
per-phase measurement that adds GPU allocator peaks to monitor.MemorySampler."""
from __future__ import annotations

import os
import random
import time
from pathlib import Path

import numpy as np
import torch
import torch.nn.functional as F

from .monitor import (MB, MemorySampler, atomic_save_npy, atomic_save_npz,  # noqa: F401  (re-exported)
                      atomic_write_json, process_memory, system_memory)


def seed_everything(seed: int) -> None:
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    torch.cuda.manual_seed_all(seed)


# ---------------------------------------------------------------- smoothing
def gaussian_kernel1d(sigma: float, truncate: float = 4.0, device=None) -> torch.Tensor:
    """Same support as scipy.ndimage.gaussian_filter: radius = int(truncate * sigma + 0.5)."""
    radius = int(truncate * sigma + 0.5)
    x = torch.arange(-radius, radius + 1, dtype=torch.float32, device=device)
    k = torch.exp(-0.5 * (x / sigma) ** 2)
    return k / k.sum()


def gaussian_blur(maps: torch.Tensor, sigma: float) -> torch.Tensor:
    """Separable Gaussian blur of [B, 1, H, W] maps with reflect padding."""
    if sigma <= 0:
        return maps
    k = gaussian_kernel1d(sigma, device=maps.device).to(maps.dtype)
    r = k.numel() // 2
    x = F.pad(maps, (r, r, 0, 0), mode="reflect")
    x = F.conv2d(x, k.view(1, 1, 1, -1))
    x = F.pad(x, (0, 0, r, r), mode="reflect")
    return F.conv2d(x, k.view(1, 1, -1, 1))


def atomic_torch_save(obj, path: Path) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    torch.save(obj, tmp)
    os.replace(tmp, path)


def gpu_memory_state() -> dict:
    if not torch.cuda.is_available():
        return {}
    return {"allocated_mb": round(torch.cuda.memory_allocated() / MB, 1),
            "reserved_mb": round(torch.cuda.memory_reserved() / MB, 1),
            "peak_allocated_mb": round(torch.cuda.max_memory_allocated() / MB, 1),
            "peak_reserved_mb": round(torch.cuda.max_memory_reserved() / MB, 1)}


class Phase(MemorySampler):
    """One phase: wall time, peak GPU memory from PyTorch's allocator (on
    Windows each reserved byte is also charged to the system commit), peak RAM
    and commit of this process, lowest free RAM and commit of the machine."""

    def __init__(self, name: str, interval: float = 0.05):
        super().__init__(interval)
        self.name = name
        self.cuda = torch.cuda.is_available()

    def __enter__(self):
        if self.cuda:
            torch.cuda.synchronize()
            torch.cuda.reset_peak_memory_stats()
        return super().__enter__()

    def __exit__(self, *exc):
        if self.cuda:
            torch.cuda.synchronize()
        super().__exit__(*exc)
        self.gpu_allocated = torch.cuda.max_memory_allocated() if self.cuda else 0
        self.gpu_reserved = torch.cuda.max_memory_reserved() if self.cuda else 0
        return False

    def summary(self) -> dict:
        return {**super().summary(),
                "gpu_peak_allocated_mb": round(self.gpu_allocated / MB, 1),
                "gpu_peak_reserved_mb": round(self.gpu_reserved / MB, 1)}


class Logger:
    def __init__(self, prefix: str = ""):
        self.prefix = prefix
        self.t0 = time.perf_counter()

    def __call__(self, msg: str) -> None:
        print(f"[{time.perf_counter() - self.t0:7.1f}s]{self.prefix} {msg}", flush=True)
