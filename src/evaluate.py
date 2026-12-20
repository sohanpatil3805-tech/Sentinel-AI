"""Metric part of a job, run in its own process without torch.

Thresholds come from the held-out normal training images only (99th
percentile of their image scores and of their per-image maximum map value);
then image and pixel metrics are computed on the official test split.
metrics.json is written last and marks the job as finished.
"""
from __future__ import annotations

import json
import os
import time
from pathlib import Path

import numpy as np

from . import config
from .data import CACHE_VERSION, cache_path
from .metrics import image_metrics, pixel_metrics, quantile_threshold
from .monitor import MB, MemorySampler, atomic_write_json, process_memory, write_failure
from .provenance import code_fingerprint


def load_test_masks(category: str) -> tuple[list[str], np.ndarray]:
    cache = cache_path(config.CACHE_DIR, category, config.IMAGE_SIZE)
    meta = json.loads((cache / "meta.json").read_text(encoding="utf-8"))
    if meta.get("version") != CACHE_VERSION or meta.get("size") != config.IMAGE_SIZE:
        raise RuntimeError(f"cache for {category} is out of date (version {meta.get('version')}, size "
                           f"{meta.get('size')}; current {CACHE_VERSION}, {config.IMAGE_SIZE}). "
                           f"Run `run.py --prepare {category}` first.")
    paths = [r["image"] for r in meta["records"] if r["split"] == "test"]
    return paths, np.load(cache / "masks.npy").astype(bool)


def thresholds_from_heldout(val_scores: np.ndarray, val_map_max: np.ndarray, quantile: float) -> dict:
    return {"image": quantile_threshold(val_scores, quantile), "pixel": quantile_threshold(val_map_max, quantile)}


def evaluate_job(method_name: str, category: str, results_dir: Path) -> dict:
    out_dir = Path(results_dir) / method_name / category
    state = {"phase": "loading predictions", "cfg": None}
    try:
        return _evaluate(method_name, category, out_dir, state)
    except Exception as exc:
        rec = write_failure(out_dir, method_name, category, state["cfg"], f"metrics ({state['phase']})", exc)
        print(f"[{method_name}/{category}] FAILED during metrics ({rec['kind']} error, {rec['exception']}): "
              f"{rec['message'][:300]} -- details in {out_dir / 'error.json'}", flush=True)
        raise


def _evaluate(method_name: str, category: str, out_dir: Path, state: dict) -> dict:
    inf = json.loads((out_dir / "inference.json").read_text(encoding="utf-8"))
    state["cfg"] = inf["config"]
    q = config.THRESHOLD_QUANTILE
    thresholds, results = {}, {}
    with MemorySampler() as ms:
        pred = np.load(out_dir / "predictions.npz")
        paths, masks = load_test_masks(category)
        if [str(p) for p in pred["test_paths"]] != paths:
            raise RuntimeError("test images are not in the order of the cached masks")
        labels = pred["test_labels"]
        for v in inf["variants"]:
            state["phase"] = f"{v} map"
            thresholds[v] = {**thresholds_from_heldout(pred[f"val_scores_{v}"], pred[f"val_map_max_{v}"], q),
                             "val_map_median": inf["val_map_median"][v]}
            maps = np.load(out_dir / f"maps_{v}.npy")
            results[v] = {"image": image_metrics(pred[f"test_scores_{v}"], labels, thresholds[v]["image"]),
                          "pixel": pixel_metrics(maps, masks, thresholds[v]["pixel"], config.PRO_FPR_LIMIT)}
            del maps
            r = results[v]
            print(f"[{method_name}/{category}] [{v}] image AUROC {r['image']['auroc']:.4f} AP {r['image']['ap']:.4f} "
                  f"F1 {r['image']['f1']:.4f} | pixel AUROC {r['pixel']['auroc']:.4f} AP {r['pixel']['ap']:.4f} "
                  f"AUPRO {r['pixel']['aupro']:.4f} F1 {r['pixel']['f1']:.4f}", flush=True)
    # This step is its own process, so the operating system's peak counters are exact;
    # the 50 ms sampler alone can miss short spikes.
    pm = process_memory()
    metric_peaks = {**ms.summary(), "ram_peak_mb": round(max(ms.peak_rss, pm["peak_rss"]) / MB, 1),
                    "commit_peak_mb": round(max(ms.peak_private, pm["peak_private"]) / MB, 1)}
    record = {**inf, "thresholds": thresholds, "results": results,
              "resources": {**inf["resources"], "metrics": metric_peaks},
              "cache_version": CACHE_VERSION,
              "provenance_at_evaluation": code_fingerprint(),
              "evaluated": time.strftime("%Y-%m-%d %H:%M:%S")}
    if (out_dir / "error.json").exists():  # an earlier attempt failed; keep it as history
        os.replace(out_dir / "error.json", out_dir / "error_previous.json")
    atomic_write_json(out_dir / "metrics.json", record)
    return record
