"""Method factory. Every method offers the same interface:

fit(train, val, workdir, log) -> dict of fit details
predict_batch(uint8 images on the device) -> {variant: (image scores [B], maps [B, H, W])}
state() / load_state(state) for checkpoints, size_bytes() for the stored model,
and `primary`, the variant reported as the method's result.
"""
from __future__ import annotations

import torch


def build_method(cfg: dict, device: torch.device, seed: int, image_size: int, blur_sigma: float):
    kind = cfg["kind"]
    if kind == "padim":
        from .padim import PaDiM as cls
    elif kind == "patchcore":
        from .patchcore import PatchCore as cls
    elif kind == "cae":
        from .cae import CAE as cls
    else:
        raise ValueError(f"unknown method kind {kind}")
    return cls(cfg, device, seed, image_size, blur_sigma)
