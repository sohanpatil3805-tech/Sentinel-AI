"""Bootstrap confidence intervals and paired method comparisons. Torch-free.

Method (frozen in protocol/protocol.json):
- **Resampling unit:** whole images, resampled with replacement within each
  category and stratified by label. Normal and anomalous images are resampled
  separately, so both counts stay fixed. Pixels in an image are correlated, so
  they are never resampled one by one; AUPRO regions travel with their image.
- **Pairing:** one set of resampled indices per category is shared by every
  method, so method differences are paired.
- **Thresholds stay fixed:** they come from held-out normals, not test data.
  F1, precision and recall intervals therefore reflect test-sampling
  variability only.
- **Intervals:** percentile intervals (2.5th and 97.5th percentiles of B
  resamples).
- **Mean over categories:** each resample's per-category values are averaged,
  which gives the bootstrap distribution of the mean.
- **Pixel metrics:** pixel AUROC, AP and AUPRO use per-image score histograms
  over shared bin edges, so one resample is a weighted sum of histograms. The
  edges are quantiles of the negative scores, of the positive scores, and of
  the negatives that overlap the positive range.
  - With one bin per distinct score the weighted computation is exact, so
    binning is the only approximation.
  - Before any interval is reported, validate_binning() compares the unit
    weights and two resamples against the exact src/metrics.py values on the
    explicitly duplicated dataset, within BINNING_TOLERANCE. The bins are
    refined 4x once if needed.
- **Point estimates:** reported values are always the exact metrics; the
  bootstrap only supplies intervals.
"""
from __future__ import annotations

import numpy as np
from scipy import ndimage

from .metrics import image_metrics, partial_area, pixel_metrics

N_BOOT = 2000
BOOT_SEED = 0
LEVEL = 0.95
N_BINS = 16384  # quantile bins per class (negatives, positives, overlapping negatives), refined 4x if needed
BINNING_TOLERANCE = 1e-4
_EIGHT = np.ones((3, 3), dtype=bool)


# ---------------------------------------------------------------- resampling
def resample_indices(labels: np.ndarray, n_boot: int = N_BOOT, seed=BOOT_SEED) -> np.ndarray:
    """[n_boot, N] image indices: normals drawn from normals and anomalies from
    anomalies, with replacement, keeping both counts."""
    labels = np.asarray(labels)
    rng = np.random.default_rng(seed)
    neg, pos = np.flatnonzero(labels == 0), np.flatnonzero(labels == 1)
    if len(neg) == 0 or len(pos) == 0:
        raise ValueError("both classes are needed")
    return np.concatenate([rng.choice(neg, (n_boot, len(neg))), rng.choice(pos, (n_boot, len(pos)))], axis=1)


def resample_weights(idx: np.ndarray, n: int) -> np.ndarray:
    """How often each image occurs in each resample: [n_boot, n]."""
    w = np.zeros((idx.shape[0], n), np.float64)
    rows = np.repeat(np.arange(idx.shape[0]), idx.shape[1])
    np.add.at(w, (rows, idx.ravel()), 1.0)
    return w


def category_seed(category_index: int, seed: int = BOOT_SEED) -> np.random.SeedSequence:
    return np.random.SeedSequence([seed, category_index])


# ---------------------------------------------------------------- weighted curves
def _auc_ap(pos_desc: np.ndarray, neg_desc: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """AUROC and AP from weighted positive/negative counts per score group, groups
    in descending score order: [B, G] each. Ties within a group are handled as in
    scikit-learn (one curve point per group)."""
    tp, fp = np.cumsum(pos_desc, 1), np.cumsum(neg_desc, 1)
    p, n = tp[:, -1:], fp[:, -1:]
    tpr, fpr = tp / p, fp / n
    tpr0 = np.concatenate([np.zeros((len(tp), 1)), tpr], 1)
    fpr0 = np.concatenate([np.zeros((len(fp), 1)), fpr], 1)
    auroc = np.sum(np.diff(fpr0, axis=1) * (tpr0[:, 1:] + tpr0[:, :-1]) / 2, axis=1)
    with np.errstate(invalid="ignore", divide="ignore"):
        precision = np.where(tp + fp > 0, tp / (tp + fp), 0.0)
    ap = np.sum(np.diff(tpr0, axis=1) * precision, axis=1)
    return auroc, ap


def _f1(tp, fp, fn):
    with np.errstate(invalid="ignore", divide="ignore"):
        precision = np.where(tp + fp > 0, tp / (tp + fp), 0.0)
        recall = np.where(tp + fn > 0, tp / (tp + fn), 0.0)
        f1 = np.where(precision + recall > 0, 2 * precision * recall / (precision + recall), 0.0)
    return f1, precision, recall


# ---------------------------------------------------------------- image level
def image_bootstrap(scores, labels, threshold: float, w: np.ndarray) -> dict:
    """Image AUROC, AP, F1, precision, recall for each row of weights w [B, N]."""
    scores = np.asarray(scores, np.float64)
    labels = np.asarray(labels).astype(bool)
    uniq, group = np.unique(-scores, return_inverse=True)  # groups in descending score order
    onehot = np.zeros((len(scores), len(uniq)))
    onehot[np.arange(len(scores)), group] = 1.0
    pos = labels.astype(np.float64)[:, None]
    auroc, ap = _auc_ap(w @ (onehot * pos), w @ (onehot * (1.0 - pos)))
    pred = scores > np.float64(threshold)
    f = lambda m: w @ m.astype(np.float64)  # noqa: E731
    f1, precision, recall = _f1(f(pred & labels), f(pred & ~labels), f(~pred & labels))
    return {"img_auroc": auroc, "img_ap": ap, "img_f1": f1, "img_precision": precision, "img_recall": recall}


# ---------------------------------------------------------------- pixel level
class PixelHistograms:
    """Per-image score histograms for fast pixel-level bootstrap.

    maps float [N, H, W]; masks bool [N, H, W] (all test images, normal ones empty).
    AUPRO regions are the 8-connected components of each image's mask, as in
    src/metrics.py."""

    def __init__(self, maps, masks, threshold: float, n_bins: int = N_BINS, fpr_limit: float = 0.3,
                 edges: np.ndarray | None = None):
        maps = np.asarray(maps, np.float32)
        masks = np.asarray(masks, bool)
        if maps.shape != masks.shape or maps.ndim != 3:
            raise ValueError("maps and masks must both be [N, H, W]")
        # Bin edges: quantiles of the negative pixel scores, of the positive ones, and
        # of the negatives that overlap the positive range (where ranking errors from
        # binning would matter most).
        if edges is not None:  # explicit edges, e.g. every distinct score (lossless, for checks)
            self._build(maps, masks, threshold, np.unique(np.asarray(edges, np.float32)), fpr_limit)
            return
        q = np.linspace(0, 1, n_bins + 1)[1:-1]
        neg_scores, pos_scores = maps[~masks], maps[masks]
        overlap = neg_scores[neg_scores >= np.quantile(pos_scores, 0.001)]
        parts = [np.quantile(neg_scores, q), np.quantile(pos_scores, q)]
        if overlap.size:
            parts.append(np.quantile(overlap, q))
        edges = np.unique(np.concatenate(parts))
        del neg_scores, pos_scores, overlap
        self._build(maps, masks, threshold, edges.astype(np.float32), fpr_limit)

    def _build(self, maps, masks, threshold, edges, fpr_limit):
        self.edges = edges
        k = len(edges) + 1
        self.n, self.k, self.fpr_limit = len(maps), k, fpr_limit
        self.neg = np.zeros((self.n, k), np.int64)
        self.pos = np.zeros((self.n, k), np.int64)
        region_hist, region_image, region_size = [], [], []
        self.tp = np.zeros(self.n)
        self.fp = np.zeros(self.n)
        self.fn = np.zeros(self.n)
        thr = np.float64(threshold)
        for i in range(self.n):
            b = np.searchsorted(self.edges, maps[i].ravel(), side="right")
            m = masks[i].ravel()
            self.neg[i] = np.bincount(b[~m], minlength=k)
            self.pos[i] = np.bincount(b[m], minlength=k)
            pred = maps[i].ravel() > thr
            self.tp[i], self.fp[i], self.fn[i] = (pred & m).sum(), (pred & ~m).sum(), (~pred & m).sum()
            if m.any():
                lab, nr = ndimage.label(masks[i], structure=_EIGHT)
                h = np.bincount(lab.ravel() * k + b, minlength=(nr + 1) * k).reshape(nr + 1, k)[1:]
                region_hist.append(h)
                region_image += [i] * nr
                region_size.append(h.sum(1))
        hist = np.concatenate(region_hist)
        size = np.concatenate(region_size).astype(np.float64)
        # Fraction of each region at or above each bin, bins in descending order.
        self.coverage = np.cumsum(hist[:, ::-1], axis=1) / size[:, None]
        self.region_image = np.array(region_image)

    def metrics(self, w: np.ndarray, chunk: int = 100) -> dict:
        """Pixel AUROC, AP, AUPRO, F1, precision, recall for each row of w [B, N]."""
        w = np.atleast_2d(np.asarray(w, np.float64))
        out = {k: [] for k in ("pix_auroc", "pix_ap", "aupro", "pix_f1", "pix_precision", "pix_recall")}
        for s in range(0, len(w), chunk):
            ws = w[s:s + chunk]
            neg = (ws @ self.neg)[:, ::-1]
            pos = (ws @ self.pos)[:, ::-1]
            auroc, ap = _auc_ap(pos, neg)
            fpr = np.cumsum(neg, 1) / neg.sum(1, keepdims=True)
            wr = ws[:, self.region_image]
            pro = (wr @ self.coverage) / wr.sum(1, keepdims=True)
            zero = np.zeros((len(ws), 1))
            fpr0, pro0 = np.concatenate([zero, fpr], 1), np.concatenate([zero, np.minimum(pro, 1.0)], 1)
            aupro = np.array([partial_area(fpr0[r], pro0[r], self.fpr_limit) / self.fpr_limit
                              for r in range(len(ws))])
            f1, precision, recall = _f1(ws @ self.tp, ws @ self.fp, ws @ self.fn)
            for key, val in (("pix_auroc", auroc), ("pix_ap", ap), ("aupro", aupro), ("pix_f1", f1),
                             ("pix_precision", precision), ("pix_recall", recall)):
                out[key].append(val)
        return {k: np.concatenate(v) for k, v in out.items()}


def validate_binning(hist: PixelHistograms, maps, masks, threshold: float, fpr_limit: float = 0.3,
                     idx: np.ndarray | None = None, n_check: int = 2) -> dict:
    """Histogram metrics against the exact src/metrics.py values, with unit weights
    and for the first `n_check` resamples of idx (exact metrics of the dataset with
    each image repeated as often as it was drawn). Binning is the only approximation:
    with one bin per distinct score the weighted computation is exact."""
    rows = [np.ones(hist.n)]
    if idx is not None:
        rows += list(resample_weights(idx[:n_check], hist.n))
    binned = hist.metrics(np.stack(rows))
    diffs = {"pix_auroc": 0.0, "pix_ap": 0.0, "aupro": 0.0, "pix_f1": 0.0}
    for r, w in enumerate(rows):
        rep = np.repeat(np.arange(hist.n), w.astype(int))
        exact = pixel_metrics(np.asarray(maps)[rep], np.asarray(masks)[rep], threshold, fpr_limit)
        for key, ek in (("pix_auroc", "auroc"), ("pix_ap", "ap"), ("aupro", "aupro"), ("pix_f1", "f1")):
            diffs[key] = max(diffs[key], abs(float(binned[key][r]) - exact[ek]))
    worst = max(diffs.values())
    return {"max_abs_diff": worst, "diffs": diffs, "checked_rows": len(rows), "n_edges": int(len(hist.edges)),
            "ok": worst <= BINNING_TOLERANCE}


# ---------------------------------------------------------------- one job
def bootstrap_job(scores, labels, maps, masks, image_threshold: float, pixel_threshold: float,
                  idx: np.ndarray, n_bins: int = N_BINS, fpr_limit: float = 0.3) -> dict:
    """Bootstrap samples of every image and pixel metric of one (method, category)
    for the shared resample indices idx [B, N]. Also returns the exact point
    estimates and the binning validation."""
    labels = np.asarray(labels)
    w = resample_weights(idx, len(labels))
    samples = image_bootstrap(scores, labels, image_threshold, w)
    for bins in (n_bins, 4 * n_bins):  # refine once if the check fails; accuracy only, no model choice
        hist = PixelHistograms(maps, masks, pixel_threshold, bins, fpr_limit)
        check = validate_binning(hist, maps, masks, pixel_threshold, fpr_limit, idx)
        if check["ok"]:
            break
    else:
        raise RuntimeError(f"histogram metrics differ from exact metrics by {check['max_abs_diff']:.2e}")
    check["n_bins_per_class"] = bins
    samples.update(hist.metrics(w))
    img = image_metrics(scores, labels, image_threshold)
    pix = pixel_metrics(maps, masks, pixel_threshold, fpr_limit)
    point = {"img_auroc": img["auroc"], "img_ap": img["ap"], "img_f1": img["f1"],
             "img_precision": img["precision"], "img_recall": img["recall"],
             "pix_auroc": pix["auroc"], "pix_ap": pix["ap"], "aupro": pix["aupro"], "pix_f1": pix["f1"],
             "pix_precision": pix["precision"], "pix_recall": pix["recall"]}
    return {"samples": samples, "point": point, "binning": check}


# ---------------------------------------------------------------- summaries
def percentile_interval(samples: np.ndarray, level: float = LEVEL) -> tuple[float, float]:
    a = (1 - level) / 2 * 100
    lo, hi = np.percentile(np.asarray(samples, np.float64), [a, 100 - a])
    return float(lo), float(hi)


def interval_table(point: dict, samples: dict, level: float = LEVEL) -> dict:
    return {k: {"value": float(point[k]), "ci": percentile_interval(samples[k], level),
                "boot_std": float(np.std(samples[k], ddof=1))} for k in samples}


def mean_over_categories(per_category: list[dict]) -> dict:
    """Bootstrap samples of the mean over categories: each resample's per-category
    values averaged. Categories are resampled independently, with equal B."""
    keys = per_category[0].keys()
    return {k: np.mean(np.stack([c[k] for c in per_category]), axis=0) for k in keys}


def paired_difference(a: np.ndarray, b: np.ndarray, level: float = LEVEL) -> dict:
    """Method A minus method B on the same resamples."""
    d = np.asarray(a, np.float64) - np.asarray(b, np.float64)
    lo, hi = percentile_interval(d, level)
    return {"mean_diff": float(d.mean()), "ci": (lo, hi), "excludes_zero": bool(lo > 0 or hi < 0),
            "fraction_not_above_zero": float(np.mean(d <= 0))}
