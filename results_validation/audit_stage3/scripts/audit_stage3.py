"""Stage-3 image-level error-analysis audit (read-only, no model, no test data).

    set OPENBLAS_NUM_THREADS=1
    D:\\venvs\\visa-patchcore\\Scripts\\python.exe -I -B results_validation\\audit_stage3\\scripts\\audit_stage3.py

Reads only:
  results_validation/patchcore_r18/p3_r0.1/<category>/  (validation_inference.json, proxy_metrics.json,
                                                        proxy_scores.npz, proxy_bootstrap.npz)
  results_validation/selection.json, results_validation/system_trace.csv
  cache/proxy_256/<category>/                           (held-out normals + synthetic defects, masks, meta)
  protocol/*.json, protocol/*.sha256, run.py + src/**/*.py (hashed for provenance)
  checkpoints/validation/patchcore_r18/p3_r0.1/*.pt     (SHA-256 and size only; never loaded)
Writes only into results_validation/audit_stage3/. Never imports torch (checked at the end),
never runs a model, never opens cache/visa_256, results/ or any VisA test file.
"""
from __future__ import annotations

import csv
import hashlib
import json
import os
import sys
from pathlib import Path

os.environ["OPENBLAS_NUM_THREADS"] = "1"
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

import matplotlib  # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from scipy import ndimage, stats  # noqa: E402
from sklearn.metrics import average_precision_score, roc_auc_score  # noqa: E402

from src import config  # noqa: E402
from src.bootstrap import N_BOOT, category_seed, percentile_interval, resample_indices  # noqa: E402
from src.provenance import code_fingerprint  # noqa: E402

OUT = ROOT / "results_validation" / "audit_stage3"
JOB = ROOT / "results_validation" / "patchcore_r18" / "p3_r0.1"
CKPT = ROOT / "checkpoints" / "validation" / "patchcore_r18" / "p3_r0.1"
PROXY = ROOT / "cache" / f"proxy_{config.IMAGE_SIZE}"
CATS = list(config.CATEGORIES)
PRIMARY = ["capsules", "pcb1", "pcb2", "pcb3", "pcb4"]
STRONG = ["candle", "chewinggum", "cashew", "pipe_fryum"]
FIG_CATS = PRIMARY + STRONG
EXPECT_PROTOCOL = "0de167d3790c400a7040d3243e562520d5e8fbae58ea05d5a6e3619b82ddba45"
EXPECT_CODE = "e9f4302cee8de4fb93b92970dddd976e8cdafa0cef9b3ab60fe7d9230b503780"
APPROVED = {"kind": "patchcore", "backbone": "resnet18", "layers": ["layer2", "layer3"], "coreset_ratio": 0.1,
            "proj_dim": 128, "n_start": 10, "batch_size": 8, "nn_chunk_mb": 64, "neighbourhood": 3,
            "image_scoring": "nn"}
METRICS = ("img_auroc", "img_ap", "pix_auroc", "pix_ap", "aupro")
N_SHOW = 6
FIG_NOTE = ("Input image and SYNTHETIC ground truth only. Per-pixel anomaly maps no longer exist; "
            "nothing here is a model prediction except the saved image-level score.")


def sha256(path: Path) -> str:
    with open(path, "rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def jload(p: Path):
    return json.loads(p.read_text(encoding="utf-8"))


# ------------------------------------------------------------------ 1. provenance and artifacts
def provenance() -> dict:
    prot = ROOT / "protocol" / "protocol.json"
    fp = code_fingerprint(ROOT)
    kept = {}
    for f in sorted((ROOT / "protocol").glob("protocol_v*.json")):
        h = f.with_suffix(".sha256")
        kept[f.name] = {"sha256": sha256(f), "recorded": h.read_text().split()[0] if h.exists() else None}
        kept[f.name]["match"] = kept[f.name]["sha256"] == kept[f.name]["recorded"]
    rows, issues = [], []
    for c in CATS:
        d = JOB / c
        r = {"category": c}
        for name in ("validation_inference.json", "proxy_metrics.json", "proxy_scores.npz", "proxy_bootstrap.npz",
                     "log.txt"):
            r[name] = (d / name).exists()
        r["error.json"] = (d / "error.json").exists()
        r["not_started.json"] = (d / "not_started.json").exists()
        r["maps_present"] = sorted(p.name for p in d.glob("proxy_maps_*.npy"))
        ck = CKPT / f"{c}.pt"
        r["checkpoint"] = ck.exists()
        if ck.exists():
            r["checkpoint_mb"] = round(ck.stat().st_size / 2 ** 20, 1)
            r["checkpoint_sha256"] = sha256(ck)  # hashed, never loaded
        pdir = PROXY / c
        r["proxy_files"] = {n: (pdir / n).exists() for n in ("images.npy", "masks.npy", "meta.json")}
        if all(r["proxy_files"].values()):
            from src.validation import proxy_sha256  # torch-free
            r["proxy_sha256_now"] = proxy_sha256(c)
        if r["validation_inference.json"] and r["proxy_metrics.json"]:
            inf, pm = jload(d / "validation_inference.json"), jload(d / "proxy_metrics.json")
            r["config_matches_approved"] = inf["config"] == APPROVED and pm["config"] == APPROVED
            r["proxy_sha256_recorded"] = inf.get("proxy_sha256")
            r["proxy_hash_match"] = r.get("proxy_sha256_now") == inf.get("proxy_sha256") == pm.get("proxy_sha256")
            for k in ("provenance", "provenance_at_evaluation"):
                r[f"{k}_code"] = pm[k]["code_sha256"]
                r[f"{k}_protocol"] = pm[k]["protocol_sha256"]
            r["generator_version"] = pm["data"]["generator_version"]
            r["candidates"] = [x["name"] for x in pm["candidates"]]
            r["variants"] = pm["variants"]
            r["label"] = pm["label"]
            r["started"], r["finished"], r["evaluated"] = inf["started"], inf["finished"], pm["evaluated"]
            r["env"] = inf.get("env")
        rows.append(r)
        if not all(r[n] for n in ("validation_inference.json", "proxy_metrics.json", "proxy_scores.npz",
                                  "proxy_bootstrap.npz", "checkpoint")):
            issues.append(f"{c}: a required stage-3 file is missing")
        if not all(r["proxy_files"].values()):
            issues.append(f"{c}: a proxy file is missing")
        if r.get("config_matches_approved") is False:
            issues.append(f"{c}: recorded config differs from the approved one")
        if r.get("proxy_hash_match") is False:
            issues.append(f"{c}: proxy hash differs from the recorded one")
        for k in ("provenance", "provenance_at_evaluation"):
            if r.get(f"{k}_code") not in (None, EXPECT_CODE):
                issues.append(f"{c}: {k} code hash {r[f'{k}_code']} != expected")
            if r.get(f"{k}_protocol") not in (None, EXPECT_PROTOCOL):
                issues.append(f"{c}: {k} protocol hash != expected")
        if r["error.json"] or r["not_started.json"]:
            issues.append(f"{c}: error.json or not_started.json present")
    extra_jobs = sorted(str(p.relative_to(ROOT / "results_validation")) for p in (ROOT / "results_validation").glob("*/*")
                        if p.is_dir() and p.parent.name != "audit_stage3" and p != JOB and p.parent.name != "logs")
    sel = jload(ROOT / "results_validation" / "selection.json")
    prot_now = sha256(prot)
    out = {"protocol_sha256_now": prot_now, "protocol_sha256_file": (ROOT / "protocol" / "protocol.sha256").read_text().split()[0],
           "protocol_matches_expected": prot_now == EXPECT_PROTOCOL,
           "code_fingerprint_now": fp, "code_matches_expected": fp["code_sha256"] == EXPECT_CODE,
           "kept_protocol_versions": kept, "categories": rows, "issues": issues,
           "other_job_folders": extra_jobs, "selection": {k: sel[k] for k in ("provenance", "expected", "inputs", "not_selected")},
           "selection_family": sel["families"]}
    if not out["code_matches_expected"]:
        issues.append(f"code fingerprint now {fp['code_sha256']} != expected {EXPECT_CODE}")
    if not out["protocol_matches_expected"]:
        issues.append("protocol hash now differs from expected")
    return out


# ------------------------------------------------------------------ 2. consolidation and consistency
def load_category(c: str) -> dict:
    d = JOB / c
    pm = jload(d / "proxy_metrics.json")
    sc = np.load(d / "proxy_scores.npz")
    bt = np.load(d / "proxy_bootstrap.npz")
    meta = jload(PROXY / c / "meta.json")
    return {"pm": pm, "scores": sc["scores_default"].astype(np.float64), "labels": sc["labels"].astype(int),
            "kinds": np.array([str(k) for k in sc["kinds"]]), "latency": sc["latency_ms"],
            "boot": {k: bt[f"default__{k}"] for k in METRICS}, "boot_seed_cat": int(bt["resample_seed_category"]),
            "meta": meta}


def consolidate(data: dict) -> tuple[list, dict, list]:
    rows, checks = [], []
    for c in CATS:
        D = data[c]
        pm, p = D["pm"], D["pm"]["results"]["default"]["point"]
        fit, res, ms = pm["fit"], pm["resources"], pm["metric_step"]
        row = {"category": c, "n_proxy": len(D["labels"]), "n_normal": int((D["labels"] == 0).sum()),
               "n_synthetic": int(D["labels"].sum()), "n_fit": pm["data"]["n_fit"]}
        for k in METRICS:
            row[k] = p[k]
            lo, hi = percentile_interval(D["boot"][k])
            row[f"{k}_ci_lo"], row[f"{k}_ci_hi"] = lo, hi
        row["S"] = pm["results"]["default"]["S"]
        s_boot = 0.5 * D["boot"]["img_auroc"] + 0.5 * D["boot"]["aupro"]
        row["S_ci_lo"], row["S_ci_hi"] = percentile_interval(s_boot)
        row.update({"latency_ms_median": pm["latency_ms_median"], "fit_seconds": fit["seconds"],
                    "coreset_seconds": fit["coreset_seconds"], "extract_seconds": fit["extract_seconds"],
                    "bank_patches": fit["bank_patches"], "patches_total": fit["patches_total"],
                    "bank_mb": fit["bank_mb"], "feature_dim": fit["dim"],
                    "fit_ram_peak_mb": fit["ram_peak_mb"], "fit_commit_peak_mb": fit["commit_peak_mb"],
                    "fit_gpu_peak_allocated_mb": fit["gpu_peak_allocated_mb"],
                    "fit_gpu_peak_reserved_mb": fit["gpu_peak_reserved_mb"],
                    "proxy_scoring_seconds": res["proxy"]["seconds"],
                    "proxy_gpu_peak_reserved_mb": res["proxy"]["gpu_peak_reserved_mb"],
                    "gpu_step_ram_peak_mb": res["process_peak_ram_mb"], "gpu_step_commit_peak_mb": res["process_peak_commit_mb"],
                    "metric_step_seconds": ms["seconds"], "metric_step_ram_peak_mb": ms["ram_peak_mb"],
                    "metric_step_commit_peak_mb": ms["commit_peak_mb"],
                    "fit_min_free_commit_mb": fit["system_commit_available_min_mb"],
                    "pixel_bins_per_class": pm["results"]["default"]["binning"]["n_bins_per_class"],
                    "binning_max_abs_diff": pm["results"]["default"]["binning"]["max_abs_diff"]})
        rows.append(row)
        # ---- consistency checks that need no model
        y, s = D["labels"], D["scores"]
        au, ap = roc_auc_score(y, s), average_precision_score(y, s)
        checks.append((c, "image AUROC recomputed from proxy_scores.npz (sklearn)", p["img_auroc"], au,
                       abs(au - p["img_auroc"]) < 1e-12))
        checks.append((c, "image AP recomputed from proxy_scores.npz (sklearn)", p["img_ap"], ap,
                       abs(ap - p["img_ap"]) < 1e-9))
        checks.append((c, "S = 0.5 image AUROC + 0.5 AUPRO", row["S"], 0.5 * p["img_auroc"] + 0.5 * p["aupro"],
                       abs(row["S"] - 0.5 * p["img_auroc"] - 0.5 * p["aupro"]) < 1e-15))
        checks.append((c, "median latency recomputed from latency_ms", pm["latency_ms_median"],
                       float(np.median(D["latency"])), abs(pm["latency_ms_median"] - np.median(D["latency"])) < 1e-9))
        checks.append((c, "labels/kinds in scores equal proxy meta", 1, 1,
                       bool(np.array_equal(y, D["meta"]["labels"]) and list(D["kinds"]) == D["meta"]["kinds"])))
        checks.append((c, "bootstrap category index", CATS.index(c), D["boot_seed_cat"], CATS.index(c) == D["boot_seed_cat"]))
        checks.append((c, "bootstrap samples per metric", N_BOOT, min(len(v) for v in D["boot"].values()),
                       all(len(v) == N_BOOT for v in D["boot"].values())))
        idx = resample_indices(y, N_BOOT, category_seed(CATS.index(c)))
        re = np.array([roc_auc_score(y[i], s[i]) for i in idx[:200]])
        err = float(np.abs(re - D["boot"]["img_auroc"][:200]).max())
        checks.append((c, "first 200 bootstrap image AUROCs re-derived from scores and the protocol seed",
                       0.0, err, err < 1e-9))
        pix_med = {k: float(np.median(D["boot"][k])) for k in ("pix_auroc", "pix_ap", "aupro")}
        ok = all(abs(pix_med[k] - p[k]) < 0.05 for k in pix_med)
        checks.append((c, "pixel bootstrap medians near the exact pixel metrics (|diff| < 0.05; maps gone, so no exact re-derivation)",
                       0.0, max(abs(pix_med[k] - p[k]) for k in pix_med), ok))
    mean = {k: float(np.mean([r[k] for r in rows])) for k in METRICS + ("S", "latency_ms_median", "fit_seconds", "bank_mb")}
    s_boot = np.mean([0.5 * data[c]["boot"]["img_auroc"] + 0.5 * data[c]["boot"]["aupro"] for c in CATS], axis=0)
    mean_ci = {k: percentile_interval(np.mean([data[c]["boot"][k] for c in CATS], axis=0)) for k in METRICS}
    mean_ci["S"] = percentile_interval(s_boot)
    pooled = {"img_auroc_pooled_raw_scores": float(roc_auc_score(np.concatenate([data[c]["labels"] for c in CATS]),
                                                                 np.concatenate([data[c]["scores"] for c in CATS]))),
              "img_ap_pooled_raw_scores": float(average_precision_score(np.concatenate([data[c]["labels"] for c in CATS]),
                                                                        np.concatenate([data[c]["scores"] for c in CATS]))),
              "n_images": int(sum(len(data[c]["labels"]) for c in CATS)),
              "n_synthetic": int(sum(data[c]["labels"].sum() for c in CATS))}
    return rows, {"mean": mean, "mean_ci": mean_ci, "pooled": pooled}, checks


# ------------------------------------------------------------------ 3. image-level error analysis
def error_analysis(c: str, D: dict) -> dict:
    y, s, kinds = D["labels"], D["scores"], D["kinds"]
    imgs = np.load(PROXY / c / "images.npy", mmap_mode="r")
    masks = np.load(PROXY / c / "masks.npy").astype(bool)
    base = np.array(D["meta"]["base_index"])
    fgf = np.array(D["meta"]["foreground_fraction"])
    norm_i, def_i = np.flatnonzero(y == 0), np.flatnonzero(y == 1)
    sn, sd = s[norm_i], s[def_i]
    # rank statistics, no threshold: share of normals scoring >= a defect, share of defects scoring <= a normal
    exceed = np.array([(sn >= v).mean() for v in sd])
    outrank = np.array([(sd <= v).mean() for v in sn])
    normal_of = {int(base[i]): int(i) for i in norm_i}
    # visual subtlety of each synthetic defect: area and mean absolute change versus its source normal
    area = masks[def_i].reshape(len(def_i), -1).sum(1)
    change = []
    for i in def_i:
        src = np.asarray(imgs[normal_of[int(base[i])]], np.float32)
        cur = np.asarray(imgs[i], np.float32)
        diff = np.abs(cur - src).max(0)
        change.append(float(diff[masks[i]].mean()))
        assert (diff[~masks[i]] == 0).all(), f"{c}: defect {i} changes pixels outside its mask"
    change = np.array(change)
    contrast = change * np.sqrt(area)
    rho_area = stats.spearmanr(area, sd).statistic
    rho_change = stats.spearmanr(change, sd).statistic
    rho_contrast = stats.spearmanr(contrast, sd).statistic
    by_kind = {}
    for k in sorted(set(kinds[def_i])):
        m = kinds[def_i] == k
        yy = np.r_[np.zeros(len(sn)), np.ones(m.sum())]
        by_kind[k] = {"n": int(m.sum()), "auroc_vs_all_normals": float(roc_auc_score(yy, np.r_[sn, sd[m]])),
                      "median_score": float(np.median(sd[m])), "median_share_normals_above": float(np.median(exceed[m])),
                      "n_below_normal_median": int((sd[m] < np.median(sn)).sum()),
                      "n_below_max_normal": int((sd[m] <= sn.max()).sum()),
                      "median_area_px": float(np.median(area[m])), "median_change": float(np.median(change[m]))}
    # natural variation of the held-out normals: per-image mean absolute deviation from the category's median normal
    nimg = np.stack([np.asarray(imgs[i], np.float32) for i in norm_i])
    med = np.median(nimg, 0)
    var_index = float(np.mean(np.abs(nimg - med).mean(axis=(1, 2, 3))))
    fallback_bases = set(np.flatnonzero(fgf >= 0.999).tolist())
    fb = np.array([int(base[i]) in fallback_bases for i in def_i])
    pos_frac = float(masks.sum() / masks.size)
    res = {"category": c, "n_proxy": int(len(y)), "n_normal": int(len(norm_i)), "n_synthetic": int(len(def_i)),
           "score_normal": {q: float(np.percentile(sn, p)) for q, p in (("min", 0), ("q25", 25), ("median", 50), ("q75", 75), ("max", 100))},
           "score_synthetic": {q: float(np.percentile(sd, p)) for q, p in (("min", 0), ("q25", 25), ("median", 50), ("q75", 75), ("max", 100))},
           "normal_mean": float(sn.mean()), "normal_std": float(sn.std(ddof=1)),
           "synthetic_mean": float(sd.mean()), "synthetic_std": float(sd.std(ddof=1)),
           "separation_d": float((sd.mean() - sn.mean()) / np.sqrt(0.5 * (sn.var(ddof=1) + sd.var(ddof=1)))),
           "auroc_recomputed": float(roc_auc_score(y, s)),
           "n_synthetic_above_all_normals": int((sd > sn.max()).sum()),
           "n_normal_below_all_synthetic": int((sn < sd.min()).sum()),
           "n_synthetic_below_normal_median": int((sd < np.median(sn)).sum()),
           "n_synthetic_in_normal_range": int(((sd >= sn.min()) & (sd <= sn.max())).sum()),
           "n_normal_in_synthetic_range": int(((sn >= sd.min()) & (sn <= sd.max())).sum()),
           "normal_score_cv": float(sn.std(ddof=1) / sn.mean()),
           "normal_image_variation_index": var_index,
           "by_kind": by_kind,
           "spearman_score_vs_area": float(rho_area), "spearman_score_vs_mean_change": float(rho_change),
           "spearman_score_vs_change_x_sqrt_area": float(rho_contrast),
           "defect_area_px_median": float(np.median(area)), "defect_mean_change_median": float(np.median(change)),
           "foreground_fallback_heldout_images": int(len(fallback_bases)),
           "foreground_fraction_median": float(np.median(fgf)),
           "fallback_defects": int(fb.sum()),
           "fallback_defect_median_share_normals_above": float(np.median(exceed[fb])) if fb.any() else None,
           "nonfallback_defect_median_share_normals_above": float(np.median(exceed[~fb])) if (~fb).any() else None,
           "positive_pixel_fraction": pos_frac,
           "synthetic_positive_pixel_fraction": float(masks[def_i].sum() / masks[def_i].size)}
    order_miss = def_i[np.argsort(sd, kind="stable")]
    order_fa = norm_i[np.argsort(-sn, kind="stable")]
    exceed_of = dict(zip(def_i.tolist(), exceed.tolist()))
    outrank_of = dict(zip(norm_i.tolist(), outrank.tolist()))
    area_of, change_of = dict(zip(def_i.tolist(), area.tolist())), dict(zip(def_i.tolist(), change.tolist()))

    def drow(i):
        return {"index": int(i), "kind": str(kinds[i]), "score": float(s[i]), "share_normals_scoring_higher_or_equal":
                exceed_of[int(i)], "area_px": int(area_of[int(i)]), "mean_change": change_of[int(i)],
                "source_normal_index": normal_of[int(base[i])], "source_foreground_fallback": int(base[i]) in fallback_bases}

    def nrow(i):
        return {"index": int(i), "score": float(s[i]), "share_synthetic_scoring_lower_or_equal": outrank_of[int(i)],
                "heldout_base": int(base[i]), "foreground_fallback": int(base[i]) in fallback_bases}

    detected = [i for i in def_i[np.argsort(-sd)] if s[i] > sn.max()]
    pick_det = [detected[int(j)] for j in np.linspace(0, len(detected) - 1, min(N_SHOW, len(detected))).round()] if detected else []
    clear_norm = [i for i in norm_i[np.argsort(sn)] if s[i] < sd.min()]
    pool_norm = clear_norm if len(clear_norm) >= N_SHOW else list(norm_i[np.argsort(sn)])
    pick_norm = [pool_norm[int(j)] for j in np.linspace(0, len(pool_norm) - 1, min(N_SHOW, len(pool_norm))).round()]
    res["lowest_scoring_synthetic"] = [drow(i) for i in order_miss[:10]]
    res["highest_scoring_normals"] = [nrow(i) for i in order_fa[:10]]
    res["examples"] = {"confident_misses": [drow(i) for i in order_miss[:N_SHOW]],
                       "confident_false_alarms": [nrow(i) for i in order_fa[:N_SHOW]],
                       "clearly_detected_synthetic": [drow(i) for i in pick_det],
                       "representative_normals": [nrow(i) for i in pick_norm],
                       "representative_normals_are_below_all_synthetic": len(clear_norm) >= N_SHOW}
    res["_arrays"] = {"sn": sn, "sd": sd, "kinds_d": kinds[def_i], "exceed": exceed, "area": area, "change": change}
    return res, imgs, masks


# ------------------------------------------------------------------ 4. figures
def _outline(ax, mask, color="red"):
    if mask.any():
        ax.contour(mask, levels=[0.5], colors=color, linewidths=0.8)


def _crop(mask, pad=14, size=256):
    ys, xs = np.nonzero(mask)
    y0, y1 = max(0, ys.min() - pad), min(size, ys.max() + pad + 1)
    x0, x1 = max(0, xs.min() - pad), min(size, xs.max() + pad + 1)
    return y0, y1, x0, x1


def figure_defects(c, rows, imgs, masks, title, path):
    if not rows:
        return None
    fig, axes = plt.subplots(len(rows), 5, figsize=(13, 2.75 * len(rows) + 0.9), squeeze=False)
    for r, row in enumerate(rows):
        i, src = row["index"], row["source_normal_index"]
        im, sim, m = np.asarray(imgs[i]).transpose(1, 2, 0), np.asarray(imgs[src]).transpose(1, 2, 0), masks[i]
        y0, y1, x0, x1 = _crop(m)
        panels = [(sim, None, f"source held-out normal #{src}"), (im, None, f"synthetic image #{i}"),
                  (m, None, "synthetic GT mask"), (im, m, "mask outlined on synthetic"),
                  (im[y0:y1, x0:x1], m[y0:y1, x0:x1], "zoom (outlined)")]
        for a, (pic, mk, t) in zip(axes[r], panels):
            a.imshow(pic, cmap="gray" if pic.ndim == 2 else None, interpolation="nearest")
            if mk is not None:
                _outline(a, mk)
            a.set_title(t, fontsize=7)
            a.set_xticks([]), a.set_yticks([])
        axes[r][0].set_ylabel(f"{c} | label 1 | {row['kind']}\nscore {row['score']:.3f}\n"
                              f"normals >= it: {100 * row['share_normals_scoring_higher_or_equal']:.0f}%\n"
                              f"area {row['area_px']} px, mean change {row['mean_change']:.0f}"
                              + ("\nsource fg fallback" if row["source_foreground_fallback"] else ""), fontsize=7)
    fig.suptitle(f"{c}: {title}\n{FIG_NOTE}", fontsize=8)
    fig.tight_layout(rect=(0, 0, 1, 0.97))
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=85)
    plt.close(fig)
    return path


def figure_normals(c, rows, imgs, title, path):
    if not rows:
        return None
    n = len(rows)
    fig, axes = plt.subplots(1, n, figsize=(2.3 * n, 3.3), squeeze=False)
    for a, row in zip(axes[0], rows):
        a.imshow(np.asarray(imgs[row["index"]]).transpose(1, 2, 0))
        a.set_title(f"#{row['index']} label 0 (normal)\nscore {row['score']:.3f}\nsynthetic <= it: "
                    f"{100 * row['share_synthetic_scoring_lower_or_equal']:.0f}%"
                    + ("\nfg fallback image" if row["foreground_fallback"] else ""), fontsize=7)
        a.set_xticks([]), a.set_yticks([])
    fig.suptitle(f"{c}: {title} (no synthetic defect, so no mask)\n{FIG_NOTE}", fontsize=7)
    fig.tight_layout(rect=(0, 0, 1, 0.88))
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=85)
    plt.close(fig)
    return path


def figure_distribution(c, res, path):
    A = res["_arrays"]
    kinds = sorted(set(A["kinds_d"]))
    fig, ax = plt.subplots(1, 2, figsize=(11, 3.4))
    bins = np.linspace(min(A["sn"].min(), A["sd"].min()), max(A["sn"].max(), A["sd"].max()), 40)
    ax[0].hist(A["sn"], bins, alpha=0.6, label=f"held-out normal (n={len(A['sn'])})", color="tab:blue")
    ax[0].hist(A["sd"], bins, alpha=0.6, label=f"synthetic defect (n={len(A['sd'])})", color="tab:red")
    ax[0].set_xlabel("saved image-level score (max patch NN distance)")
    ax[0].legend(fontsize=7)
    ax[0].set_title(f"{c}: proxy image AUROC {res['auroc_recomputed']:.4f}", fontsize=8)
    groups = [A["sn"]] + [A["sd"][A["kinds_d"] == k] for k in kinds]
    ax[1].boxplot(groups, tick_labels=["normal"] + kinds, showfliers=True)
    ax[1].axhline(np.max(A["sn"]), color="tab:blue", ls=":", lw=0.8, label="max normal score")
    ax[1].legend(fontsize=7)
    ax[1].set_title("scores by synthetic defect type", fontsize=8)
    fig.suptitle("PROXY VALIDATION (synthetic defects on held-out normals); not test results", fontsize=7)
    fig.tight_layout()
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=85)
    plt.close(fig)
    return path


def figure_overview(results, path):
    fig, ax = plt.subplots(figsize=(12, 4))
    data, labels = [], []
    for c in CATS:
        A = results[c]["_arrays"]
        med, iqr = np.median(A["sn"]), np.subtract(*np.percentile(A["sn"], [75, 25]))
        data += [(A["sn"] - med) / iqr, (A["sd"] - med) / iqr]
        labels += [f"{c}\nN", "D"]
    b = ax.boxplot(data, tick_labels=labels, showfliers=False, patch_artist=True)
    for k, p in enumerate(b["boxes"]):
        p.set_facecolor("tab:blue" if k % 2 == 0 else "tab:red")
        p.set_alpha(0.5)
    ax.axhline(0, color="gray", lw=0.5)
    ax.set_ylabel("score, centred on the normal median,\nin units of the normal IQR")
    ax.tick_params(axis="x", labelsize=6)
    ax.set_title("Normal (N) vs synthetic-defect (D) image scores per category, normalised by each category's normals "
                 "(proxy validation, not test)", fontsize=8)
    fig.tight_layout()
    fig.savefig(path, dpi=90)
    plt.close(fig)
    return path


# ------------------------------------------------------------------ 5. resources from the run's trace
def trace_summary() -> dict:
    f = ROOT / "results_validation" / "system_trace.csv"
    rows = list(csv.DictReader(open(f, encoding="utf-8")))
    free = [int(r["commit_limit_mb"]) - int(r["commit_used_mb"]) for r in rows]
    gpu = [int(r["gpu_used_mib"]) for r in rows]
    ram = [int(r["ram_available_mb"]) for r in rows]
    return {"samples": len(rows), "start": rows[0]["timestamp"], "end": rows[-1]["timestamp"],
            "min_free_commit_mb": min(free), "max_free_commit_mb": max(free), "max_gpu_used_mib": max(gpu),
            "max_gpu_util_pct": max(int(r["gpu_util_pct"]) for r in rows), "min_ram_available_mb": min(ram),
            "commit_limit_mb_range": [min(int(r["commit_limit_mb"]) for r in rows), max(int(r["commit_limit_mb"]) for r in rows)]}


# ------------------------------------------------------------------ main
def main():
    prov = provenance()
    data = {c: load_category(c) for c in CATS}
    rows, avg, checks = consolidate(data)
    results, figs = {}, []
    vis = OUT / "category_visualizations"
    for c in CATS:
        res, imgs, masks = error_analysis(c, data[c])
        results[c] = res
        if c in FIG_CATS:
            ex = res["examples"]
            figs.append(figure_distribution(c, res, vis / c / "score_distribution.png"))
            figs.append(figure_defects(c, ex["confident_misses"], imgs, masks,
                                       "most confident misses: lowest-scoring synthetic defects", vis / c / "confident_misses.png"))
            figs.append(figure_normals(c, ex["confident_false_alarms"], imgs,
                                       "most confident false alarms: highest-scoring held-out normals",
                                       vis / c / "confident_false_alarms.png"))
            figs.append(figure_defects(c, ex["clearly_detected_synthetic"], imgs, masks,
                                       "clearly detected synthetic defects (score above every normal), spread over that range",
                                       vis / c / "clearly_detected_synthetic.png"))
            figs.append(figure_normals(c, ex["representative_normals"], imgs,
                                       "representative held-out normals" + (" (all score below every synthetic defect)"
                                       if ex["representative_normals_are_below_all_synthetic"] else " (spread over the normal score range)"),
                                       vis / c / "representative_normals.png"))
        del imgs, masks
    figs.append(figure_overview(results, vis / "all_categories_score_overview.png"))
    # selection check
    sel = prov["selection_family"]["patchcore_r18"]
    cand = sel["candidates"][0]
    checks.append(("all", "selection mean S equals the mean of the 12 per-category S", cand["mean_S"], avg["mean"]["S"],
                   abs(cand["mean_S"] - avg["mean"]["S"]) < 1e-12))
    checks.append(("all", "selection 95% CI re-derived from the 12 bootstrap files (lower)", cand["S_ci"][0],
                   avg["mean_ci"]["S"][0], abs(cand["S_ci"][0] - avg["mean_ci"]["S"][0]) < 1e-12))
    checks.append(("all", "selection 95% CI re-derived from the 12 bootstrap files (upper)", cand["S_ci"][1],
                   avg["mean_ci"]["S"][1], abs(cand["S_ci"][1] - avg["mean_ci"]["S"][1]) < 1e-12))
    checks.append(("all", "selection latency = median of the 12 category medians", cand["latency_ms_median"],
                   float(np.median([r["latency_ms_median"] for r in rows])),
                   abs(cand["latency_ms_median"] - np.median([r["latency_ms_median"] for r in rows])) < 1e-12))
    trace = trace_summary()
    # CSV
    with open(OUT / "category_comparison.csv", "w", newline="", encoding="utf-8") as f:
        extra = ["separation_d", "n_synthetic_above_all_normals", "n_normal_below_all_synthetic",
                 "n_synthetic_below_normal_median", "normal_score_cv", "normal_image_variation_index",
                 "defect_area_px_median", "defect_mean_change_median", "spearman_score_vs_change_x_sqrt_area",
                 "foreground_fallback_heldout_images", "positive_pixel_fraction"]
        w = csv.DictWriter(f, fieldnames=list(rows[0]) + extra)
        w.writeheader()
        for r in rows:
            w.writerow({**r, **{k: results[r["category"]][k] for k in extra}})
    for c in CATS:
        results[c].pop("_arrays")
    torch_loaded = "torch" in sys.modules
    summary = {"label": "PROXY VALIDATION audit (synthetic defects on held-out normals), not test results",
               "provenance": prov, "consolidated": rows, "averages": avg, "checks": [
                   {"category": a, "check": b, "recorded": d1, "recomputed": d2, "ok": bool(ok)} for a, b, d1, d2, ok in checks],
               "error_analysis": results, "trace": trace, "figures": [str(p.relative_to(OUT)) for p in figs if p],
               "torch_imported": torch_loaded}
    (OUT / "scripts" / "audit_results.json").write_text(json.dumps(summary, indent=1, default=float), encoding="utf-8")
    print("issues:", prov["issues"] or "none")
    print("checks failed:", [x for x in summary["checks"] if not x["ok"]] or "none")
    print("torch imported:", torch_loaded)
    print("figures:", len(summary["figures"]))
    assert not torch_loaded


if __name__ == "__main__":
    main()
