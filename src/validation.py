"""Stage 3 of the frozen protocol (protocol/protocol.json): proxy validation.

**What a job does:** fits one candidate configuration on a category's fit split
(official training normals minus the held-out 10%), then scores that category's
proxy validation set (held-out normals plus synthetic defects, src/synthetic.py).

**Isolation:** only the training-only image cache is read, so test images are
never decoded in this stage. No threshold, F1 or test metric is computed.

**Steps:** like the trial, the GPU step (run_validation_job) and the torch-free
metric step (evaluate_validation_job) run in separate processes.

**Outputs:** results_validation/<family>/<job>/<category>/.

**Pairing:** proxy metrics are bootstrapped with the protocol's paired resamples
(one index set per category, shared by every candidate) for the selection rule.
"""
from __future__ import annotations

import copy
import hashlib
import json
import platform
import time
from pathlib import Path

import numpy as np

from . import config
from .monitor import MB, MemorySampler, atomic_save_npy, atomic_save_npz, atomic_write_json, process_memory, \
    write_failure

PROTOCOL_FILE = config.PROJECT_ROOT / "protocol" / "protocol.json"
VALIDATION_DIR = config.PROJECT_ROOT / "results_validation"
VALIDATION_CKPT_DIR = config.CHECKPOINT_DIR / "validation"
PROXY_METRICS = ("img_auroc", "img_ap", "pix_auroc", "pix_ap", "aupro")


def load_protocol() -> dict:
    return json.loads(PROTOCOL_FILE.read_text(encoding="utf-8"))


def validation_jobs(protocol: dict) -> list[dict]:
    """Every fit to run in stage 3 and the candidates each yields. A job is one
    fitted model; PatchCore jobs score both image-scoring rules from one bank."""
    c = protocol["candidates"]
    jobs = [{"family": "padim", "job": k["name"], "settings": k["settings"],
             "candidates": [{"name": k["name"], "variant": "default"}]} for k in c["padim"]]
    for fam in ("patchcore_r18", "patchcore_wrn50"):
        g = c[fam]["grid"]
        for p in g["neighbourhood"]:
            for r in g["coreset_ratio"]:
                job = f"p{p}_r{r}"
                cands = [{"name": f"{job}_nn", "variant": "default"}]
                scoring = "nn"
                if "reweighted" in g["image_scoring"]:
                    cands.append({"name": f"{job}_reweighted", "variant": "reweighted"})
                    scoring = "both"
                jobs.append({"family": fam, "job": job, "candidates": cands,
                             "settings": {"neighbourhood": p, "coreset_ratio": r, "image_scoring": scoring}})
    jobs += [{"family": "cae", "job": k["name"], "settings": k["settings"],
              "candidates": [{"name": k["name"], "variant": "ssim"}]} for k in c["cae"] if not k.get("optional")]
    return jobs


def baseline_candidate(protocol: dict, family: str) -> str:
    if family in ("patchcore_r18", "patchcore_wrn50"):
        b = protocol["candidates"][family]["baseline"]
        return f"p{b['neighbourhood']}_r{b['coreset_ratio']}_{b['image_scoring']}"
    return "baseline"


def job_config(family: str, settings: dict) -> dict:
    """Baseline settings of the family (src/config.py, exactly the trial's) with the
    candidate's changes applied."""
    cfg = copy.deepcopy(config.METHODS[family])
    cfg.update(settings)
    return cfg


def job_dir(root: Path, family: str, job: str, category: str) -> Path:
    return Path(root) / family / job / category


PROXY_FILES = ("meta.json", "images.npy", "masks.npy")


def proxy_sha256(category: str) -> str:
    """Content hash of a category's proxy set (its meta, images and masks), recorded
    with every result so a result is never reused or combined across proxy sets."""
    out = Path(config.CACHE_DIR) / f"proxy_{config.IMAGE_SIZE}" / category  # = synthetic.proxy_path
    h = hashlib.sha256()
    for name in PROXY_FILES:
        with open(out / name, "rb") as f:
            h.update(name.encode() + b"\0" + hashlib.file_digest(f, "sha256").digest())
    return h.hexdigest()


def check_protocol_consistency(protocol: dict) -> None:
    from .synthetic import GENERATOR_VERSION
    want = protocol["proxy_validation"]["generator_version"]
    if want != GENERATOR_VERSION:
        raise SystemExit(f"protocol names synthetic-defect generator v{want} but the code is v{GENERATOR_VERSION}: "
                         "a protocol amendment must be approved and applied before stage 3 runs")


# ---------------------------------------------------------------- GPU step
def run_validation_job(family: str, job: str, category: str, root: Path = VALIDATION_DIR,
                       ckpt_root: Path = VALIDATION_CKPT_DIR) -> dict:
    out_dir = job_dir(root, family, job, category)
    state = {"phase": "setup", "cfg": None}
    try:
        return _run_validation_job(family, job, category, out_dir, Path(ckpt_root), state)
    except Exception as exc:
        from .experiment import record_failure
        rec = record_failure(out_dir, f"{family}/{job}", category, state["cfg"], state["phase"], exc)
        print(f"[{family}/{job}/{category}] FAILED during {state['phase']} ({rec['kind']} error, {rec['exception']}): "
              f"{rec['message'][:300]}", flush=True)
        raise


def _run_validation_job(family, job, category, out_dir, ckpt_root, state) -> dict:
    import shutil

    import torch

    from .common import Logger, Phase, atomic_torch_save, seed_everything
    from .data import load_training_split, read_split
    from .experiment import _free_gpu, predict_dataset
    from .methods import build_method
    from .provenance import code_fingerprint
    from .synthetic import load_proxy

    protocol = load_protocol()
    check_protocol_consistency(protocol)
    spec = next(j for j in validation_jobs(protocol) if j["family"] == family and j["job"] == job)
    cfg = state["cfg"] = job_config(family, spec["settings"])
    if not torch.cuda.is_available():
        raise SystemExit("CUDA is not available")
    log = Logger(f" [{family}/{job}/{category}]")
    torch.set_float32_matmul_precision("highest")
    seed_everything(config.SEED)
    device = torch.device("cuda")
    started = time.strftime("%Y-%m-%d %H:%M:%S")
    torch.zeros(1, device=device)

    state["phase"] = "data loading"
    records = read_split(config.DATA_ROOT, config.SPLIT_CSV, [category])
    test_paths = {r.image for r in records if r.split == "test"}
    data = load_training_split(config.DATA_ROOT, records, category, config.IMAGE_SIZE, config.CACHE_DIR,
                               config.VAL_FRACTION, config.SEED, log=log)
    proxy = load_proxy(category)
    proxy_hash = proxy_sha256(category)
    fp = proxy["meta"]["fingerprint"]
    if fp["heldout_paths"] != data["heldout_paths"] or set(fp["heldout_paths"]) & test_paths \
            or set(data["fit_paths"]) & test_paths or set(data["fit_paths"]) & set(fp["heldout_paths"]):
        raise RuntimeError("proxy set, fit split and test split are not disjoint as required")
    if fp["generator_version"] != protocol["proxy_validation"]["generator_version"]:
        raise RuntimeError("proxy set was built with another generator version; rebuild it")
    log(f"fit {len(data['fit'])} training normals; proxy {len(proxy['labels'])} images "
        f"({int(proxy['labels'].sum())} synthetic defects); settings {cfg}")

    state["phase"] = "fit"
    method = build_method(cfg, device, config.SEED, config.IMAGE_SIZE, config.BLUR_SIGMA)
    ckpt = ckpt_root / family / job / f"{category}.pt"
    work = ckpt_root / family / job / f"{category}_work"
    if ckpt.exists() and torch.load(ckpt, map_location="cpu", weights_only=True)["config"] == cfg:
        payload = torch.load(ckpt, map_location="cpu", weights_only=True)
        method.load_state(payload["state"])
        fit_record = dict(payload["fit_record"], loaded_from_checkpoint=True)
        del payload
    else:
        _free_gpu()
        with Phase("fit") as ph:
            info = method.fit(data["fit"], data["heldout"], work, log)
        fit_record = {**info, **ph.summary()}
        if info.get("resumed_from_iteration", 0) > 0:
            fit_record["session_seconds"], fit_record["seconds"] = fit_record["seconds"], info["train_seconds_total"]
        atomic_torch_save({"config": cfg, "state": method.state(), "fit_record": fit_record}, ckpt)
        shutil.rmtree(work, ignore_errors=True)
        log(f"fit done in {ph.seconds:.1f}s; GPU peak {ph.gpu_reserved / MB:.0f} MB reserved; "
            f"lowest free system commit {ph.min_commit_available / MB:.0f} MB")

    state["phase"] = "proxy scoring"
    _free_gpu()
    images = np.asarray(proxy["images"])
    for i in range(3):  # warm-up on normal proxy images
        method.predict_batch(torch.from_numpy(images[i:i + 1]).to(device))
    with Phase("proxy") as ph_proxy:
        out, latency = predict_dataset(method, images, 1, device, timed=True)

    state["phase"] = "saving"
    arrays = {"labels": proxy["labels"], "kinds": np.array(proxy["kinds"]), "latency_ms": np.array(latency)}
    map_of, saved = {}, {}
    for v, (scores, maps) in out.items():
        arrays[f"scores_{v}"] = scores
        same = next((u for u, m in saved.items() if np.array_equal(m, maps)), None)  # PatchCore rules share a map
        if same is None:
            atomic_save_npy(out_dir / f"proxy_maps_{v}.npy", maps)  # removed again by the metric step
            saved[v] = maps
        map_of[v] = same or v
    atomic_save_npz(out_dir / "proxy_scores.npz", **arrays)
    mem = process_memory()
    record = {"stage": 3, "family": family, "job": job, "category": category, "config": cfg,
              "candidates": spec["candidates"], "variants": list(out), "map_of": map_of, "fit": fit_record,
              "data": {"n_fit": len(data["fit"]), "n_proxy": len(proxy["labels"]),
                       "n_synthetic": int(proxy["labels"].sum()), "generator_version": fp["generator_version"]},
              "proxy_sha256": proxy_hash,
              "env": {"python": platform.python_version(), "torch": torch.__version__, "cuda": torch.version.cuda,
                      "cudnn": torch.backends.cudnn.version(), "gpu": torch.cuda.get_device_name(0),
                      "numpy": np.__version__},
              "resources": {"proxy": {**ph_proxy.summary(), "latency_ms_median": float(np.median(latency))},
                            "model_mb": round(method.size_bytes() / MB, 2),
                            "process_peak_ram_mb": round(mem["peak_rss"] / MB, 1),
                            "process_peak_commit_mb": round(mem["peak_private"] / MB, 1)},
              "provenance": code_fingerprint(), "started": started, "finished": time.strftime("%Y-%m-%d %H:%M:%S")}
    atomic_write_json(out_dir / "validation_inference.json", record)
    log(f"proxy scored: median {np.median(latency):.1f} ms/image; process peak commit {mem['peak_private'] / MB:.0f} MB")
    return record


# ---------------------------------------------------------------- metric step (no torch)
# Thresholds are not applied on the proxy (they come from the same held-out normals),
# so F1 is not computed there; AUROC, AP and AUPRO are threshold-free.
def proxy_image_metrics(scores, labels, idx) -> dict:
    from .bootstrap import image_bootstrap, resample_weights
    from .metrics import image_metrics
    s = image_bootstrap(scores, labels, np.inf, resample_weights(idx, len(labels)))
    ex = image_metrics(scores, labels, np.inf)
    return {"point": {"img_auroc": ex["auroc"], "img_ap": ex["ap"]},
            "samples": {"img_auroc": s["img_auroc"], "img_ap": s["img_ap"]}}


def proxy_pixel_metrics(maps, masks, idx) -> dict:
    from .bootstrap import N_BINS, PixelHistograms, resample_weights, validate_binning
    from .metrics import pixel_metrics
    for bins in (N_BINS, 4 * N_BINS):  # refine once if needed: numerical accuracy only
        hist = PixelHistograms(maps, masks, np.inf, bins)
        check = validate_binning(hist, maps, masks, np.inf, idx=idx)
        if check["ok"]:
            break
    else:
        raise RuntimeError(f"histogram metrics differ from exact metrics by {check['max_abs_diff']:.2e}")
    check["n_bins_per_class"] = bins
    s = hist.metrics(resample_weights(idx, len(maps)))
    ex = pixel_metrics(maps, masks, np.inf)
    return {"point": {"pix_auroc": ex["auroc"], "pix_ap": ex["ap"], "aupro": ex["aupro"]},
            "samples": {k: s[k] for k in ("pix_auroc", "pix_ap", "aupro")}, "binning": check}


def evaluate_validation_job(family: str, job: str, category: str, root: Path = VALIDATION_DIR) -> dict:
    out_dir = job_dir(root, family, job, category)
    inf = json.loads((out_dir / "validation_inference.json").read_text(encoding="utf-8"))
    try:
        return _evaluate(family, job, category, out_dir, inf)
    except Exception as exc:
        write_failure(out_dir, f"{family}/{job}", category, inf["config"], "proxy metrics", exc)
        raise


def _evaluate(family, job, category, out_dir, inf) -> dict:
    from .bootstrap import N_BOOT, category_seed, resample_indices
    from .provenance import code_fingerprint
    from .synthetic import load_proxy

    if inf.get("proxy_sha256") != proxy_sha256(category):
        raise RuntimeError("the proxy set changed since the GPU step scored it: rerun the GPU step")
    proxy = load_proxy(category)
    pred = np.load(out_dir / "proxy_scores.npz")
    if not np.array_equal(pred["labels"], proxy["labels"]):
        raise RuntimeError("proxy labels changed since scoring")
    idx = resample_indices(proxy["labels"], N_BOOT, category_seed(config.CATEGORIES.index(category)))
    results, samples = {}, {}
    pixel = {}
    with MemorySampler() as ms:
        for v in inf["variants"]:
            m = inf["map_of"][v]
            if m not in pixel:
                maps = np.load(out_dir / f"proxy_maps_{m}.npy")
                pixel[m] = proxy_pixel_metrics(maps, proxy["masks"], idx)
                del maps
            img = proxy_image_metrics(pred[f"scores_{v}"], proxy["labels"], idx)
            point = {**img["point"], **pixel[m]["point"]}
            results[v] = {"point": point, "binning": pixel[m]["binning"], "map_of": m,
                          "S": 0.5 * point["img_auroc"] + 0.5 * point["aupro"]}
            for k, arr in {**img["samples"], **pixel[m]["samples"]}.items():
                samples[f"{v}__{k}"] = arr
            r = results[v]
            print(f"[{family}/{job}/{category}] [{v}] proxy image AUROC {r['point']['img_auroc']:.4f} "
                  f"AUPRO {r['point']['aupro']:.4f} S {r['S']:.4f}", flush=True)
    atomic_save_npz(out_dir / "proxy_bootstrap.npz", resample_seed_category=config.CATEGORIES.index(category), **samples)
    pm = process_memory()
    record = {**inf, "results": results, "latency_ms_median": float(np.median(pred["latency_ms"])),
              "metric_step": {**ms.summary(), "ram_peak_mb": round(max(ms.peak_rss, pm["peak_rss"]) / MB, 1),
                              "commit_peak_mb": round(max(ms.peak_private, pm["peak_private"]) / MB, 1)},
              "provenance_at_evaluation": code_fingerprint(), "evaluated": time.strftime("%Y-%m-%d %H:%M:%S"),
              "label": "PROXY VALIDATION (synthetic defects on held-out normals), not test results"}
    atomic_write_json(out_dir / "proxy_metrics.json", record)
    for m in set(inf["map_of"].values()):  # maps can be regenerated from the checkpoint; scores are kept
        (out_dir / f"proxy_maps_{m}.npy").unlink(missing_ok=True)
    return record
