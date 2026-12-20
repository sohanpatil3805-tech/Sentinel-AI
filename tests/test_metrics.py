import numpy as np
import pytest
from scipy import ndimage
from sklearn.metrics import average_precision_score, roc_auc_score

from src.metrics import image_metrics, partial_area, pixel_metrics, quantile_threshold


def _toy_data(seed=0, n=6, size=24, ties=True):
    rng = np.random.default_rng(seed)
    masks = np.zeros((n, size, size), bool)
    # Images 0 and 1 stay defect-free. The others get one to three rectangles,
    # including touching ones, so regions differ in size.
    for i in range(2, n):
        for _ in range(rng.integers(1, 4)):
            y, x = rng.integers(0, size - 6, 2)
            h, w = rng.integers(1, 7, 2)
            masks[i, y:y + h, x:x + w] = True
    maps = rng.random((n, size, size)) + 0.6 * masks
    if ties:
        maps = np.round(maps, 1)  # many equal scores
    return maps.astype(np.float32), masks


def _bruteforce_aupro(maps, masks, limit):
    """Every distinct value as a threshold, overlap computed region by region."""
    regions = []
    for i, m in enumerate(masks):
        labelled, k = ndimage.label(m, structure=np.ones((3, 3)))
        regions += [(i, labelled == j) for j in range(1, k + 1)]
    neg = ~masks
    fprs, pros = [0.0], [0.0]
    for t in np.unique(maps)[::-1]:
        pred = maps >= t
        fprs.append((pred & neg).sum() / neg.sum())
        pros.append(np.mean([pred[i][r].mean() for i, r in regions]))
    return partial_area(fprs, pros, limit) / limit


@pytest.mark.parametrize("ties", [True, False])
def test_pixel_auroc_and_ap_match_sklearn(ties):
    maps, masks = _toy_data(ties=ties)
    out = pixel_metrics(maps, masks, threshold=0.5)
    # float64 reference: scikit-learn 1.10 computes precision in the input dtype.
    y, s = masks.ravel(), maps.ravel().astype(np.float64)
    assert out["auroc"] == pytest.approx(roc_auc_score(y, s), abs=1e-12)
    assert out["ap"] == pytest.approx(average_precision_score(y, s), abs=1e-12)


@pytest.mark.parametrize("seed,ties", [(0, True), (1, True), (2, False)])
def test_aupro_matches_bruteforce(seed, ties):
    maps, masks = _toy_data(seed=seed, ties=ties)
    for limit in (0.3, 0.05, 1.0):
        out = pixel_metrics(maps, masks, threshold=0.5, fpr_limit=limit)
        assert out["aupro"] == pytest.approx(_bruteforce_aupro(maps, masks, limit), abs=1e-9)


def test_perfect_and_random_maps():
    _, masks = _toy_data(seed=3, n=40, size=48, ties=False)
    perfect = pixel_metrics(masks.astype(np.float32), masks, threshold=0.5)
    assert perfect["auroc"] == 1.0 and perfect["ap"] == 1.0 and perfect["aupro"] == pytest.approx(1.0)
    assert perfect["f1"] == 1.0
    noise = np.random.default_rng(0).random(masks.shape).astype(np.float32)
    rand = pixel_metrics(noise, masks, threshold=0.5)
    # Random scores: overlap ~ FPR, so the normalized area to 0.3 is ~0.15.
    assert rand["aupro"] == pytest.approx(0.15, abs=0.02)
    assert rand["auroc"] == pytest.approx(0.5, abs=0.02)


def test_region_weighting_is_per_region_not_per_pixel():
    masks = np.zeros((2, 20, 20), bool)
    masks[0, 0:10, 0:10] = True  # large region, detected
    masks[1, 15:17, 15:17] = True  # small region, missed
    maps = np.zeros(masks.shape, np.float32)
    maps[0, 0:10, 0:10] = 1.0
    maps[1, 0:3, 0:3] = 0.5  # 9 false-positive pixels, ranked above the small region
    out = pixel_metrics(maps, masks, threshold=0.75)
    assert out["n_regions"] == 2
    # Half the regions are found at FPR 0. A per-pixel overlap would say 100/104.
    assert out["aupro"] == pytest.approx(_bruteforce_aupro(maps, masks, 0.3), abs=1e-12)
    assert 0.5 <= out["aupro"] < 0.6


def test_partial_area_interpolates_at_limit():
    x = np.array([0.0, 0.2, 0.5, 1.0])
    assert partial_area(x, x, 0.3) == pytest.approx(0.045)
    assert partial_area(x, np.ones(4), 0.3) == pytest.approx(0.3)
    assert partial_area(x, x, 1.0) == pytest.approx(0.5)


def test_image_metrics_at_fixed_threshold():
    labels = np.array([0, 0, 0, 1, 1, 1])
    scores = np.array([0.1, 0.2, 0.6, 0.5, 0.7, 0.9])
    out = image_metrics(scores, labels, threshold=0.55)
    assert out["tp"] == 2 and out["fp"] == 1 and out["fn"] == 1
    assert out["precision"] == pytest.approx(2 / 3) and out["recall"] == pytest.approx(2 / 3)
    assert out["f1"] == pytest.approx(2 / 3) and out["fpr"] == pytest.approx(1 / 3)
    assert out["auroc"] == pytest.approx(roc_auc_score(labels, scores))


def test_quantile_threshold():
    s = np.arange(101, dtype=float)
    assert quantile_threshold(s, 0.99) == pytest.approx(99.0)
    assert (s > quantile_threshold(s, 0.99)).sum() == 1


def test_pixel_threshold_compared_exactly_not_in_float32():
    # The trial's patchcore_r18/pipe_fryum case: float32(threshold) is above the threshold,
    # so a pixel equal to float32(threshold) is above it and must count as anomalous.
    thr = 1.3570464754104614
    assert float(np.float32(thr)) > thr
    maps = np.zeros((2, 4, 4), np.float32)
    masks = np.zeros((2, 4, 4), bool)
    maps[1, 0, 0] = np.float32(thr)
    masks[1, 0, 0] = True
    out = pixel_metrics(maps, masks, threshold=thr)
    assert out["tp"] == 1 and out["fn"] == 0
