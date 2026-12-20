"""Stage 5 of the protocol: bootstrap analysis and report inputs for the frozen stage-4
results (PatchCore ResNet18 p3_r0.1_nn, OFFICIAL TEST). Torch-free; no model is run.

Reads (all read-only): results_final/patchcore_r18/<category>/{predictions.npz, maps_default.npy,
metrics.json}, cache/visa_256/<category>/{meta.json, masks.npy}, full-resolution VisA test masks
(and test-image headers for their size only), results_validation/ (proxy point metrics).
Writes only results_final_analysis/.

Pre-specified analyses (protocol `bootstrap`, `reporting`; plan reports/STAGE4_EVALUATION_PLAN.md):
1. Per category: B = 2000 stratified whole-image resamples, seed SeedSequence([0, category
   index]), percentile 2.5-97.5 intervals for every metric (src/bootstrap.bootstrap_job,
   pixel metrics by validated histogram binning). Point values are the exact metrics, and
   must equal the stage-4 metrics.json values.
2. Means over all 12 categories and over the 10 untouched categories (protocol
   test_categories_untouched), with intervals from the per-resample category mean.
3. Robustness rule (protocol reporting.robustness): a statement about a primary metric's mean
   is made only if the 12- and 10-category results agree. Operational definition fixed here,
   before any interval was computed: they agree when each mean lies inside the other's 95%
   interval; otherwise the statement is marked "not robust".
4. Full-resolution reference AUPRO@0.3: each 256x256 map is upsampled bilinearly (Pillow) to its
   image's original size and AUPRO regions are the 8-connected components of the
   full-resolution mask. Computed with per-region histograms over 16384 threshold edges
   (quantiles of the category's 256-px normal-pixel scores); the same binned procedure is
   validated against the exact 256-px AUPRO first.
5. Threshold sensitivity: the 99th-percentile held-out thresholds are re-estimated on 2000
   resamples of the held-out normals only (seed SeedSequence([5, category index])); reported are
   the threshold interval and the image F1 over those thresholds, plus pixel F1 at the
   interval ends. Descriptive only.
6. Proxy-versus-test rank agreement of per-category image AUROC and AUPRO (Spearman, Kendall),
   a diagnostic never used for any choice.
"""
from __future__ import annotations

import json
import time
from pathlib import Path

import numpy as np
from scipy import ndimage, stats

from . import config
from .bootstrap import N_BOOT, bootstrap_job, category_seed, interval_table, mean_over_categories, \
    percentile_interval, resample_indices
from .metrics import image_metrics, partial_area, pixel_metrics, quantile_threshold

FINAL = config.PROJECT_ROOT / "results_final" / "patchcore_r18"
OUT = config.PROJECT_ROOT / "results_final_analysis"
PROXY = config.PROJECT_ROOT / "results_validation" / "patchcore_r18" / "p3_r0.1"
PRIMARY = ("img_auroc", "aupro")
_EIGHT = np.ones((3, 3), bool)
N_EDGES = 16384
LABEL = "OFFICIAL TEST (stage 4 results, stage 5 analysis)"


def load_final(category: str) -> dict:
    """Frozen stage-4 outputs of one category, with the 256-px test masks aligned by path."""
    d = FINAL / category
    with np.load(d / "predictions.npz") as z:
        pred = {k: z[k] for k in z.files}
    maps = np.load(d / "maps_default.npy")
    rec = json.loads((d / "metrics.json").read_text(encoding="utf-8"))
    meta = json.loads((config.CACHE_DIR / f"visa_{config.IMAGE_SIZE}" / category / "meta.json").read_text(encoding="utf-8"))
    test = [r for r in meta["records"] if r["split"] == "test"]
    masks = np.load(config.CACHE_DIR / f"visa_{config.IMAGE_SIZE}" / category / "masks.npy").astype(bool)
    if [r["image"] for r in test] != list(pred["test_paths"]) or len(masks) != len(test) or maps.shape != masks.shape:
        raise RuntimeError(f"{category}: stage-4 predictions, maps and cached masks are not aligned")
    if not np.array_equal(np.array([r["label"] for r in test]), pred["test_labels"]):
        raise RuntimeError(f"{category}: labels differ between cache and predictions")
    return {"pred": pred, "maps": maps, "masks": masks, "records": test, "metrics": rec}


# ---------------------------------------------------------------- binned AUPRO (for the full-resolution reference)
def threshold_edges(maps: np.ndarray, masks: np.ndarray, n_edges: int = N_EDGES) -> np.ndarray:
    """Ascending threshold edges: quantiles 0.6-1 of the normal (non-defect) pixel scores,
    which covers false-positive rates up to about 0.4."""
    neg = maps[~masks].astype(np.float64)
    return np.unique(np.quantile(neg, np.linspace(0.6, 1.0, n_edges)))


class BinnedPro:
    """Accumulates, per threshold edge, normal pixels above it and each region's pixels above it."""

    def __init__(self, edges: np.ndarray):
        self.edges = edges
        self.neg = np.zeros(len(edges) + 1, np.int64)
        self.regions = []  # (counts per bin, region size)

    def _counts(self, values: np.ndarray) -> np.ndarray:
        return np.bincount(np.searchsorted(self.edges, values, side="right"), minlength=len(self.edges) + 1)

    def add(self, amap: np.ndarray, mask: np.ndarray) -> None:
        self.neg += self._counts(amap[~mask])
        if mask.any():
            lab, k = ndimage.label(mask, structure=_EIGHT)
            for j in range(1, k + 1):
                v = amap[lab == j]
                self.regions.append((self._counts(v), v.size))

    def aupro(self, fpr_limit: float = 0.3) -> dict:
        # bin b holds values with exactly b edges <= value; "above edge e_j" = bins j+1 .. K
        above = lambda c: np.cumsum(c[::-1])[::-1][1:]  # noqa: E731  above[j] = count in bins > j
        n_neg = self.neg.sum()
        fpr = above(self.neg) / n_neg
        pro = np.mean([above(c) / n for c, n in self.regions], axis=0)
        fpr, pro = fpr[::-1], pro[::-1]  # thresholds descending: fpr and pro non-decreasing
        fpr, pro = np.concatenate([[0.0], fpr]), np.concatenate([[0.0], pro])
        return {"aupro": partial_area(fpr, pro, fpr_limit) / fpr_limit, "n_regions": len(self.regions),
                "n_negative_pixels": int(n_neg), "max_fpr_covered": float(fpr.max())}


def binned_aupro_256(maps, masks, edges) -> dict:
    acc = BinnedPro(edges)
    for m, k in zip(maps, masks):
        acc.add(m, k)
    return acc.aupro()


def full_resolution_aupro(category: str, data: dict, edges: np.ndarray) -> dict:
    from PIL import Image
    acc = BinnedPro(edges)
    for r, m in zip(data["records"], data["maps"]):
        if r["mask"]:
            mask = np.asarray(Image.open(config.DATA_ROOT / r["mask"])) > 0
            if mask.ndim == 3:
                mask = mask.any(-1)
            h, w = mask.shape
        else:
            with Image.open(config.DATA_ROOT / r["image"]) as im:  # header only: original size
                w, h = im.size
            mask = np.zeros((h, w), bool)
        up = np.asarray(Image.fromarray(m.astype(np.float32)).resize((w, h), Image.Resampling.BILINEAR), np.float32)
        acc.add(up, mask)
    return acc.aupro()


# ---------------------------------------------------------------- threshold sensitivity
def threshold_sensitivity(data: dict, category_index: int, n_boot: int = N_BOOT) -> dict:
    pred, q = data["pred"], config.THRESHOLD_QUANTILE
    val_s, val_m = pred["val_scores_default"].astype(np.float64), pred["val_map_max_default"].astype(np.float64)
    rng = np.random.default_rng(np.random.SeedSequence([5, category_index]))
    idx = rng.integers(0, len(val_s), (n_boot, len(val_s)))
    t_img = np.array([quantile_threshold(val_s[i], q) for i in idx])
    t_pix = np.array([quantile_threshold(val_m[i], q) for i in idx])
    scores, labels = pred["test_scores_default"], pred["test_labels"]
    f1 = np.array([image_metrics(scores, labels, t)["f1"] for t in t_img])
    lo, hi = percentile_interval(t_pix)
    pix_f1 = {"at_lower_threshold": pixel_metrics(data["maps"], data["masks"], lo)["f1"],
              "at_upper_threshold": pixel_metrics(data["maps"], data["masks"], hi)["f1"]}
    return {"n_heldout": len(val_s), "image_threshold": data["metrics"]["thresholds"]["default"]["image"],
            "image_threshold_ci": percentile_interval(t_img), "image_f1_ci_over_thresholds": percentile_interval(f1),
            "pixel_threshold": data["metrics"]["thresholds"]["default"]["pixel"], "pixel_threshold_ci": (lo, hi),
            "pixel_f1_at_threshold_ci_ends": pix_f1}


# ---------------------------------------------------------------- robustness rule
def robustness(mean12: dict, mean10: dict) -> dict:
    """Agree iff each mean lies inside the other's 95% interval (definition fixed in the module docstring)."""
    out = {}
    for k in mean12:
        a, b = mean12[k], mean10[k]
        agree = a["ci"][0] <= b["value"] <= a["ci"][1] and b["ci"][0] <= a["value"] <= b["ci"][1]
        out[k] = {"mean_12": a["value"], "ci_12": a["ci"], "mean_10": b["value"], "ci_10": b["ci"],
                  "agree": bool(agree), "statement": "robust" if agree else "not robust"}
    return out


# ---------------------------------------------------------------- driver
def run(out_dir: Path = OUT) -> dict:
    from .provenance import code_fingerprint
    out_dir.mkdir(parents=True, exist_ok=False)
    protocol = json.loads((config.PROJECT_ROOT / "protocol" / "protocol.json").read_text(encoding="utf-8"))
    untouched = protocol["test_categories_untouched"]
    t0, per_cat, samples, checks = time.time(), {}, {}, []
    for ci, c in enumerate(config.CATEGORIES):
        t = time.time()
        d = load_final(c)
        thr = d["metrics"]["thresholds"]["default"]
        labels = d["pred"]["test_labels"]
        idx = resample_indices(labels, N_BOOT, category_seed(ci))
        res = bootstrap_job(d["pred"]["test_scores_default"], labels, d["maps"], d["masks"], thr["image"], thr["pixel"], idx)
        # exact point values must equal the frozen stage-4 metrics
        s4 = d["metrics"]["results"]["default"]
        ref = {"img_auroc": s4["image"]["auroc"], "img_ap": s4["image"]["ap"], "img_f1": s4["image"]["f1"],
               "pix_auroc": s4["pixel"]["auroc"], "pix_ap": s4["pixel"]["ap"], "aupro": s4["pixel"]["aupro"],
               "pix_f1": s4["pixel"]["f1"]}
        diff = max(abs(res["point"][k] - v) for k, v in ref.items())
        checks.append({"category": c, "check": "stage-5 exact point = stage-4 metrics.json", "max_abs_diff": diff, "ok": diff < 1e-9})
        edges = threshold_edges(d["maps"], d["masks"])
        b256 = binned_aupro_256(d["maps"], d["masks"], edges)
        bdiff = abs(b256["aupro"] - s4["pixel"]["aupro"])
        checks.append({"category": c, "check": "binned AUPRO at 256 px = exact AUPRO (validates the full-res method)",
                       "max_abs_diff": bdiff, "ok": bdiff < 1e-3})
        full = full_resolution_aupro(c, d, edges)
        sens = threshold_sensitivity(d, ci)
        per_cat[c] = {"n_test": int(len(labels)), "n_anomalous": int(labels.sum()),
                      "intervals": interval_table(res["point"], res["samples"]), "binning": res["binning"],
                      "aupro_full_resolution": full["aupro"], "aupro_256_binned": b256["aupro"],
                      "n_regions_256": int(s4["pixel"]["n_regions"]), "n_regions_full": full["n_regions"],
                      "threshold_sensitivity": sens, "test_exposed_in_trial": c not in untouched,
                      "latency_ms_median": float(np.median(d["pred"]["latency_ms"]))}
        samples[c] = res["samples"]
        np.savez_compressed(out_dir / f"bootstrap_{c}.npz", **res["samples"])
        print(f"[stage5] {c}: done in {time.time() - t:.0f}s", flush=True)
    keys = list(samples[config.CATEGORIES[0]])
    def summary(cats):
        boot = mean_over_categories([samples[c] for c in cats])
        point = {k: float(np.mean([per_cat[c]["intervals"][k]["value"] for c in cats])) for k in keys}
        return {k: {"value": point[k], "ci": percentile_interval(boot[k])} for k in keys}
    mean12, mean10 = summary(config.CATEGORIES), summary(untouched)
    full12 = float(np.mean([per_cat[c]["aupro_full_resolution"] for c in config.CATEGORIES]))
    full10 = float(np.mean([per_cat[c]["aupro_full_resolution"] for c in untouched]))
    # proxy-versus-test rank agreement (diagnostic only)
    proxy = {c: json.loads((PROXY / c / "proxy_metrics.json").read_text(encoding="utf-8"))["results"]["default"]["point"]
             for c in config.CATEGORIES}
    rank = {}
    for m_test, m_proxy in (("img_auroc", "img_auroc"), ("aupro", "aupro")):
        for name, cats in (("12", config.CATEGORIES), ("10_untouched", untouched)):
            x = [proxy[c][m_proxy] for c in cats]
            y = [per_cat[c]["intervals"][m_test]["value"] for c in cats]
            rank[f"{m_test}_{name}"] = {"spearman": float(stats.spearmanr(x, y).statistic),
                                        "kendall": float(stats.kendalltau(x, y).statistic), "n": len(cats)}
    out = {"label": LABEL, "generated": time.strftime("%Y-%m-%d %H:%M:%S"), "provenance_stage5": code_fingerprint(),
           "stage4_code_sha256": json.loads((FINAL / "candle" / "metrics.json").read_text(encoding="utf-8"))["provenance"]["code_sha256"],
           "n_boot": N_BOOT, "per_category": per_cat, "mean_12": mean12, "mean_10_untouched": mean10,
           "robustness": robustness({k: mean12[k] for k in PRIMARY}, {k: mean10[k] for k in PRIMARY}),
           "aupro_full_resolution_mean": {"12": full12, "10_untouched": full10},
           "proxy_vs_test_rank_agreement": rank, "checks": checks, "seconds": round(time.time() - t0, 1)}
    (out_dir / "stage5_results.json").write_text(json.dumps(out, indent=1, default=float), encoding="utf-8")
    return out


if __name__ == "__main__":
    import os
    os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
    r = run()
    bad = [c for c in r["checks"] if not c["ok"]]
    print("checks failed:", bad or "none")
