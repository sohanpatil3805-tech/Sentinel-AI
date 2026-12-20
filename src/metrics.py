"""Evaluation metrics.

Image level: AUROC, average precision (AP), and F1 at a fixed threshold.
Pixel level: AUROC, AP, AUPRO up to a false-positive rate of 0.3, and F1 at a
fixed threshold.

Thresholds come from held-out normal training images (see quantile_threshold),
never from test images. Pixel AUROC, AP and AUPRO are exact: they come from one
sort of all test pixels, with no threshold grid. AUPRO follows Bergmann et al.,
"The MVTec Anomaly Detection Dataset" (IJCV 2021): every connected defect
region (8-connected) counts equally, the false-positive rate is taken over all
defect-free pixels of all test images, and the curve is integrated up to the
limit and divided by it.
"""
from __future__ import annotations

import numpy as np
from scipy import ndimage
from sklearn.metrics import average_precision_score, roc_auc_score

_EIGHT_CONNECTED = np.ones((3, 3), dtype=bool)


def quantile_threshold(normal_scores, quantile: float) -> float:
    """Threshold flagging about (1 - quantile) of normal samples."""
    s = np.asarray(normal_scores, dtype=np.float64).ravel()
    if s.size == 0:
        raise ValueError("no normal scores to set a threshold from")
    return float(np.quantile(s, quantile))


def _binary_stats(pred: np.ndarray, truth: np.ndarray) -> dict:
    tp = int(np.count_nonzero(pred & truth))
    fp = int(np.count_nonzero(pred & ~truth))
    fn = int(np.count_nonzero(~pred & truth))
    tn = int(truth.size - tp - fp - fn)
    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / (tp + fn) if tp + fn else 0.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    return {"f1": f1, "precision": precision, "recall": recall,
            "fpr": fp / (fp + tn) if fp + tn else 0.0, "tp": tp, "fp": fp, "fn": fn, "tn": tn}


def image_metrics(scores, labels, threshold: float) -> dict:
    """labels: 1 = anomaly. An image is predicted anomalous when score > threshold."""
    scores = np.asarray(scores, dtype=np.float64)
    labels = np.asarray(labels).astype(bool)
    if scores.shape != labels.shape or labels.all() or not labels.any():
        raise ValueError("need matching scores and labels with both classes present")
    out = {"auroc": float(roc_auc_score(labels, scores)),
           "ap": float(average_precision_score(labels, scores)),
           "threshold": float(threshold)}
    out.update(_binary_stats(scores > threshold, labels))
    return out


def partial_area(x, y, x_max: float) -> float:
    """Area under the piecewise-linear curve (x, y) from x[0] to x_max.
    x must be nondecreasing; y is interpolated linearly at x_max."""
    x = np.asarray(x, dtype=np.float64)
    y = np.asarray(y, dtype=np.float64)
    k = int(np.searchsorted(x, x_max, side="right"))
    if k == 0:
        return 0.0
    xs, ys = x[:k], y[:k]
    if k < x.size and xs[-1] < x_max:
        x0, x1, y0, y1 = x[k - 1], x[k], y[k - 1], y[k]
        xs = np.append(xs, x_max)
        ys = np.append(ys, y0 + (y1 - y0) * (x_max - x0) / (x1 - x0))
    return float(np.trapezoid(ys, xs))


def _region_weights(masks: np.ndarray) -> tuple[np.ndarray, int]:
    """Each pixel of a defect region gets 1 / (region size); others get 0."""
    weights = np.zeros(masks.shape, dtype=np.float64)
    n_regions = 0
    for i, m in enumerate(masks):
        if not m.any():
            continue
        labelled, k = ndimage.label(m, structure=_EIGHT_CONNECTED)
        per_region = np.zeros(k + 1)
        per_region[1:] = 1.0 / np.bincount(labelled.ravel(), minlength=k + 1)[1:]
        weights[i] = per_region[labelled]
        n_regions += k
    return weights, n_regions


def pixel_metrics(maps, masks, threshold: float, fpr_limit: float = 0.3) -> dict:
    """maps: float [N, H, W] anomaly maps; masks: bool [N, H, W] ground truth,
    all test images (normal ones have empty masks). A pixel is predicted
    anomalous when its value > threshold."""
    maps = np.asarray(maps, dtype=np.float32)
    masks = np.asarray(masks, dtype=bool)
    if maps.ndim != 3 or maps.shape != masks.shape:
        raise ValueError(f"maps {maps.shape} and masks {masks.shape} must both be [N, H, W]")
    if not masks.any() or masks.all():
        raise ValueError("masks need both defect and defect-free pixels")

    out = {"threshold": float(threshold)}
    # Compare in float64: a Python float against float32 maps would be rounded to
    # float32 first, and a pixel at exactly float32(threshold) could be miscounted.
    out.update(_binary_stats(maps > np.float64(threshold), masks))

    scores = maps.ravel()
    truth = masks.ravel()
    order = np.argsort(scores)[::-1]  # descending; ties are grouped below
    sorted_scores = scores[order]
    # Last position of each run of equal scores: one curve point per distinct threshold.
    ends = np.append(np.flatnonzero(sorted_scores[1:] != sorted_scores[:-1]), scores.size - 1)
    del sorted_scores

    tp = np.cumsum(truth[order], dtype=np.int64)[ends]
    fp = ends + 1 - tp
    n_pos = int(truth.sum())
    n_neg = truth.size - n_pos
    tpr = np.concatenate([[0.0], tp / n_pos])
    fpr = np.concatenate([[0.0], fp / n_neg])
    precision = tp / (tp + fp)
    out["auroc"] = float(np.trapezoid(tpr, fpr))
    out["ap"] = float(np.sum(np.diff(np.concatenate([[0.0], tp / n_pos])) * precision))

    weights, n_regions = _region_weights(masks)
    pro = np.cumsum(weights.ravel()[order])[ends] / n_regions
    del weights, order
    pro = np.concatenate([[0.0], np.minimum(pro, 1.0)])
    out["aupro"] = partial_area(fpr, pro, fpr_limit) / fpr_limit
    out["aupro_fpr_limit"] = fpr_limit
    out["n_regions"] = n_regions
    return out
