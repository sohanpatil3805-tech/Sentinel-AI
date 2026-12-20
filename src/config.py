"""Experiment settings.

Every value here was fixed before any test-set result was seen. Nothing in this
project chooses a parameter or threshold by looking at test images.
"""
from __future__ import annotations

import copy
from pathlib import Path

CATEGORIES = (
    "candle", "capsules", "cashew", "chewinggum", "fryum", "macaroni1",
    "macaroni2", "pcb1", "pcb2", "pcb3", "pcb4", "pipe_fryum",
)
PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_ROOT = PROJECT_ROOT / "VisA"
SPLIT_CSV = "split_csv/1cls.csv"  # official VisA one-class split
CACHE_DIR = PROJECT_ROOT / "cache"
RESULTS_DIR = PROJECT_ROOT / "results"
CHECKPOINT_DIR = PROJECT_ROOT / "checkpoints"

IMAGE_SIZE = 256  # images and masks resized straight to 256x256: no center crop
SEED = 0

# A held-out part of the official training normals. It is used only to set the
# operating thresholds, never to fit a model.
VAL_FRACTION = 0.1
# Threshold = this quantile of held-out normal scores (about 1% false alarms on
# normal images). Image level: quantile of image scores. Pixel level: quantile
# of each normal image's maximum anomaly-map value.
THRESHOLD_QUANTILE = 0.99
PRO_FPR_LIMIT = 0.3
BLUR_SIGMA = 4.0  # Gaussian smoothing of anomaly maps, as in PaDiM and PatchCore

# Memory note: on Windows every byte of GPU memory a process reserves is also
# charged to the system commit (RAM + page file), on top of ~1.2 GB for loading
# torch and CUDA. Batch and chunk sizes below keep each job's GPU reservation small.
METHODS: dict[str, dict] = {
    "padim": {
        "kind": "padim",
        "backbone": "resnet18",
        "layers": ["layer1", "layer2", "layer3"],
        "n_dims": 100,  # random subset of the 448 concatenated channels
        "eps": 0.01,  # added to every covariance diagonal
        "batch_size": 16,  # was 32: pcb3 failed on system commit
        "inverse_chunk": 512,  # positions per Cholesky inversion
    },
    "patchcore_r18": {
        "kind": "patchcore",
        "backbone": "resnet18",
        "layers": ["layer2", "layer3"],
        "coreset_ratio": 0.1,
        "proj_dim": 128,  # random projection used only to pick the coreset
        "n_start": 10,
        "batch_size": 8,
        "nn_chunk_mb": 64,  # distance-matrix chunk at test time (was 256)
        # Amendment 4: made explicit, with the PatchCore defaults (src/methods/patchcore.py), so this
        # config equals the stage-3 checkpoints' and run.py can load them for stage 4. No computation changes.
        "neighbourhood": 3,
        "image_scoring": "nn",
    },
    "patchcore_wrn50": {
        "kind": "patchcore",
        "backbone": "wide_resnet50_2",
        "layers": ["layer2", "layer3"],
        "coreset_ratio": 0.1,
        "proj_dim": 128,
        "n_start": 10,
        "batch_size": 8,
        "nn_chunk_mb": 64,
    },
    "cae": {
        "kind": "cae",
        "base_channels": 32,
        "latent_channels": 128,  # 8x8x128 bottleneck
        "batch_size": 8,  # was 16 (1.4 GB reserved): pcb3 failed on system commit
        "iterations": 8000,  # same number of epochs as 4000 iterations of batch 16
        "lr": 1e-3,
        "min_lr": 1e-5,
        "amp": True,
        "eval_every": 500,
        "top_fraction": 0.01,  # image score = mean of the top 1% anomaly-map pixels
        "ssim_window": 11,
        "ssim_sigma": 1.5,
    },
}


def method_config(name: str, overrides: list[str] | None = None) -> dict:
    """Copy of a method's settings, with optional 'key=value' overrides."""
    if name not in METHODS:
        raise KeyError(f"unknown method {name!r}; choose from {sorted(METHODS)}")
    cfg = copy.deepcopy(METHODS[name])
    for item in overrides or []:
        key, sep, raw = item.partition("=")
        if not sep or key not in cfg:
            raise ValueError(f"bad override {item!r} for {name}; keys: {sorted(cfg)}")
        old = cfg[key]
        if isinstance(old, bool):
            cfg[key] = raw.lower() in ("1", "true", "yes")
        elif isinstance(old, int):
            cfg[key] = int(raw)
        elif isinstance(old, float):
            cfg[key] = float(raw)
        else:
            cfg[key] = raw
    return cfg
