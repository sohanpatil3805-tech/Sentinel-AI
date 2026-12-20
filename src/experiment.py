"""GPU part of one (method, category) job, run in its own process:

1. Fit on the official training normals minus a held-out 10%, or load the
   checkpoint of an earlier fit.
2. Score the held-out normals (used later to set the thresholds).
3. Score the official test images one at a time, timing each image.
4. Save scores and float32 anomaly maps; inference.json is written last and
   marks this part as finished.

Metrics are computed afterwards by src/evaluate.py in a process that never
imports torch, so the CUDA libraries (about 1.2 GB of commit on Windows) and
the metric arrays are never in memory at the same time.
"""
from __future__ import annotations

import gc
import platform
import shutil
import time
from pathlib import Path

import numpy as np
import torch

from . import config
from .common import (MB, Logger, Phase, atomic_save_npy, atomic_save_npz, atomic_torch_save, atomic_write_json,
                     gpu_memory_state, process_memory, seed_everything, system_memory)
from .data import load_category, read_split
from .methods import build_method
from .monitor import write_failure
from .provenance import code_fingerprint

EVAL_BATCH = 8  # held-out scoring; test images are scored one at a time
N_QUALITATIVE = (4, 1)  # anomalous, normal test images shown in figures


def qualitative_indices(labels: np.ndarray) -> np.ndarray:
    """First anomalous and normal test images in split order (not hand-picked)."""
    return np.concatenate([np.flatnonzero(labels == 1)[:N_QUALITATIVE[0]],
                           np.flatnonzero(labels == 0)[:N_QUALITATIVE[1]]])


def predict_dataset(method, images: np.ndarray, batch_size: int, device, timed: bool = False):
    """{variant: (scores [N], maps [N, H, W])}, plus per-batch latency in ms if timed.
    Latency covers host-to-device copy, model, scoring, map and copy back."""
    collected: dict[str, tuple[list, list]] = {}
    latencies = []
    for s in range(0, len(images), batch_size):
        t0 = time.perf_counter()
        out = method.predict_batch(torch.from_numpy(images[s:s + batch_size]).to(device))
        out = {k: (sc.float().cpu().numpy(), mp.float().cpu().numpy()) for k, (sc, mp) in out.items()}
        if timed:
            latencies.append((time.perf_counter() - t0) * 1000.0)
        for k, (sc, mp) in out.items():
            collected.setdefault(k, ([], []))
            collected[k][0].append(sc)
            collected[k][1].append(mp)
    return {k: (np.concatenate(a), np.concatenate(b)) for k, (a, b) in collected.items()}, latencies


def _free_gpu():
    gc.collect()
    torch.cuda.empty_cache()


def record_failure(out_dir: Path, method_name: str, category: str, cfg: dict | None, phase: str,
                   exc: BaseException) -> dict:
    """error.json with the phase, the error, and GPU and RAM state. Call inside the except block."""
    return write_failure(out_dir, method_name, category, cfg, phase, exc, gpu=gpu_memory_state())


def run_job(method_name: str, category: str, results_dir: Path, checkpoint_dir: Path,
            overrides: list[str], force: bool) -> dict:
    """Run the GPU part; on failure write error.json and re-raise."""
    state = {"phase": "setup", "cfg": None}
    out_dir = Path(results_dir) / method_name / category
    try:
        return _run_job(method_name, category, results_dir, checkpoint_dir, overrides, force, state)
    except Exception as exc:
        rec = record_failure(out_dir, method_name, category, state["cfg"], state["phase"], exc)
        print(f"[{method_name}/{category}] FAILED during {state['phase']} ({rec['kind']} error, "
              f"{rec['exception']}): {rec['message'][:300]} -- details in {out_dir / 'error.json'}", flush=True)
        raise


def _run_job(method_name, category, results_dir, checkpoint_dir, overrides, force, state) -> dict:
    if not torch.cuda.is_available():
        raise SystemExit("CUDA is not available")
    log = Logger(f" [{method_name}/{category}]")
    torch.set_float32_matmul_precision("highest")  # no TF32 in distance computations
    cfg = state["cfg"] = config.method_config(method_name, overrides)
    seed_everything(config.SEED)
    device = torch.device("cuda")
    out_dir = Path(results_dir) / method_name / category
    ckpt_path = Path(checkpoint_dir) / method_name / f"{category}.pt"
    work_dir = Path(checkpoint_dir) / method_name / f"{category}_work"
    started = time.strftime("%Y-%m-%d %H:%M:%S")
    if force:
        ckpt_path.unlink(missing_ok=True)
        shutil.rmtree(work_dir, ignore_errors=True)
        for name in ("metrics.json", "inference.json"):
            (out_dir / name).unlink(missing_ok=True)

    torch.zeros(1, device=device)  # load CUDA before measuring the baseline
    base, sysm = process_memory(), system_memory()
    log(f"GPU {torch.cuda.get_device_name(0)}; this process commits {base['private'] / MB:.0f} MB after "
        f"loading CUDA; system commit free {sysm['commit_available'] / MB:.0f} of {sysm['commit_limit'] / MB:.0f} MB; "
        f"settings {cfg}")

    state["phase"] = "data loading"
    records = read_split(config.DATA_ROOT, config.SPLIT_CSV, [category])
    data = load_category(config.DATA_ROOT, records, category, config.IMAGE_SIZE, config.CACHE_DIR,
                         config.VAL_FRACTION, config.SEED, log=log)
    log(f"data: {len(data.train)} fit / {len(data.val)} held-out normal / {len(data.test)} test "
        f"({int(data.test_labels.sum())} anomalous)")

    state["phase"] = "fit"
    method = build_method(cfg, device, config.SEED, config.IMAGE_SIZE, config.BLUR_SIGMA)
    if ckpt_path.exists():
        payload = torch.load(ckpt_path, map_location="cpu", weights_only=True)
        if payload["config"] != cfg:
            raise SystemExit(f"{ckpt_path} was made with other settings. To refit only this job, run: "
                             f"run.py --methods {method_name} --categories {category} --force "
                             "(this replaces this job's checkpoint and results)")
        method.load_state(payload["state"])
        fit_record = dict(payload["fit_record"], loaded_from_checkpoint=True)
        del payload  # do not keep a host copy of the model (489 MB for a WRN50 bank) for the whole job
        log(f"loaded fitted model from {ckpt_path}")
    else:
        _free_gpu()
        with Phase("fit") as ph:
            info = method.fit(data.train, data.val, work_dir, log)
        fit_record = {**info, **ph.summary()}
        if info.get("resumed_from_iteration", 0) > 0:  # resumed CAE: count every session, keep this one too
            fit_record["session_seconds"] = fit_record["seconds"]
            fit_record["seconds"] = info["train_seconds_total"]
        atomic_torch_save({"config": cfg, "state": method.state(), "fit_record": fit_record}, ckpt_path)
        shutil.rmtree(work_dir, ignore_errors=True)  # in-progress training state no longer needed
        log(f"fit done in {ph.seconds:.1f}s; GPU peak {ph.gpu_allocated / MB:.0f} MB allocated, "
            f"{ph.gpu_reserved / MB:.0f} MB reserved; process peak RAM {ph.peak_rss / MB:.0f} MB, "
            f"commit {ph.peak_private / MB:.0f} MB; lowest free system commit {ph.min_commit_available / MB:.0f} MB")

    state["phase"] = "held-out normal scoring"
    _free_gpu()
    with Phase("val") as ph_val:
        val_out, _ = predict_dataset(method, data.val, EVAL_BATCH, device)
    val_scores = {v: s for v, (s, _) in val_out.items()}
    val_map_max = {v: m.reshape(len(m), -1).max(1) for v, (_, m) in val_out.items()}
    val_map_median = {v: float(np.median(m)) for v, (_, m) in val_out.items()}
    del val_out

    state["phase"] = "test inference"
    _free_gpu()
    for i in range(3):  # warm-up: kernel selection, allocator
        method.predict_batch(torch.from_numpy(data.val[i:i + 1]).to(device))
    with Phase("test") as ph_test:
        test_out, latency = predict_dataset(method, data.test, 1, device, timed=True)
    log(f"test pass: {len(data.test)} images, median {np.median(latency):.1f} ms/image; "
        f"GPU peak {ph_test.gpu_reserved / MB:.0f} MB reserved")

    state["phase"] = "saving"
    for v, (_, maps) in test_out.items():
        atomic_save_npy(out_dir / f"maps_{v}.npy", maps)  # float32: metrics are computed from these
    arrays = {"test_labels": data.test_labels, "test_paths": np.array(data.test_paths),
              "test_defects": np.array(data.test_defects), "latency_ms": np.array(latency)}
    for v in test_out:
        arrays[f"test_scores_{v}"] = test_out[v][0]
        arrays[f"val_scores_{v}"] = val_scores[v]
        arrays[f"val_map_max_{v}"] = val_map_max[v]
    if hasattr(method, "reconstruct"):
        idx = qualitative_indices(data.test_labels)
        arrays["recon_index"] = idx
        arrays["recon"] = method.reconstruct(torch.from_numpy(data.test[idx]).to(device))
    atomic_save_npz(out_dir / "predictions.npz", **arrays)

    mem = process_memory()
    record = {
        "method": method_name,
        "category": category,
        "primary_variant": method.primary,
        "variants": list(test_out),
        "config": cfg,
        "protocol": {"split_csv": config.SPLIT_CSV, "image_size": config.IMAGE_SIZE,
                     "val_fraction": config.VAL_FRACTION, "threshold_quantile": config.THRESHOLD_QUANTILE,
                     "pro_fpr_limit": config.PRO_FPR_LIMIT, "blur_sigma": config.BLUR_SIGMA, "seed": config.SEED},
        "data": {"n_fit": len(data.train), "n_val": len(data.val), "n_test": len(data.test),
                 "n_test_anomalous": int(data.test_labels.sum())},
        "val_map_median": val_map_median,
        "fit": fit_record,
        "resources": {
            "val": ph_val.summary(),
            "test": {**ph_test.summary(), "batch_size": 1,
                     "latency_ms_median": float(np.median(latency)),
                     "latency_ms_p95": float(np.percentile(latency, 95)),
                     "latency_ms_mean": float(np.mean(latency))},
            "model_mb": round(method.size_bytes() / MB, 2),
            "baseline_commit_mb": round(base["private"] / MB, 1),
            "process_peak_ram_mb": round(mem["peak_rss"] / MB, 1),
            "process_peak_commit_mb": round(mem["peak_private"] / MB, 1),
        },
        "env": {"python": platform.python_version(), "torch": torch.__version__,
                "cuda": torch.version.cuda, "cudnn": torch.backends.cudnn.version(),
                "gpu": torch.cuda.get_device_name(0), "numpy": np.__version__},
        "provenance": code_fingerprint(),
        "started": started,
        "finished": time.strftime("%Y-%m-%d %H:%M:%S"),
    }
    atomic_write_json(out_dir / "inference.json", record)
    log(f"saved predictions; process peak RAM {mem['peak_rss'] / MB:.0f} MB, peak commit {mem['peak_private'] / MB:.0f} MB")
    return record
