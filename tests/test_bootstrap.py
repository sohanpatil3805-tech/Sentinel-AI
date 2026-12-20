import numpy as np
import pytest
from scipy.ndimage import gaussian_filter
from scipy.stats import norm
from sklearn.metrics import average_precision_score, roc_auc_score

from src.bootstrap import (PixelHistograms, image_bootstrap, mean_over_categories, paired_difference,
                           percentile_interval, resample_indices, resample_weights, validate_binning)
from src.metrics import image_metrics, pixel_metrics


def _controlled_pixel_data(seed=0, n=24, size=48, ties=False):
    """Controlled maps: blurred ground truth plus noise; images 0-5 defect-free."""
    rng = np.random.default_rng(seed)
    masks = np.zeros((n, size, size), bool)
    for i in range(6, n):
        for _ in range(rng.integers(1, 4)):
            y, x = rng.integers(2, size - 10, 2)
            h, w = rng.integers(1, 9, 2)
            masks[i, y:y + h, x:x + w] = True
    maps = np.stack([gaussian_filter(m.astype(float), 1.5) for m in masks]) + rng.normal(0, 0.15, masks.shape)
    if ties:
        maps = np.round(maps, 2)
    labels = masks.reshape(n, -1).any(1).astype(int)
    return maps.astype(np.float32), masks, labels


def test_resample_indices_are_stratified_and_seeded():
    labels = np.array([0] * 10 + [1] * 30)
    idx = resample_indices(labels, 500, seed=3)
    assert idx.shape == (500, 40)
    assert np.all(labels[idx[:, :10]] == 0) and np.all(labels[idx[:, 10:]] == 1)
    assert np.array_equal(idx, resample_indices(labels, 500, seed=3))
    w = resample_weights(idx, 40)
    assert np.all(w[:, :10].sum(1) == 10) and np.all(w[:, 10:].sum(1) == 30)


def test_weighted_image_metrics_match_sklearn_with_sample_weights():
    rng = np.random.default_rng(0)
    labels = np.array([0] * 40 + [1] * 60)
    scores = np.round(rng.normal(labels * 1.2, 1.0), 1)  # with ties
    w = resample_weights(resample_indices(labels, 20, seed=1), len(labels))
    out = image_bootstrap(scores, labels, threshold=0.6, w=w)
    for b in range(20):
        keep = w[b] > 0
        assert out["img_auroc"][b] == pytest.approx(roc_auc_score(labels[keep], scores[keep], sample_weight=w[b][keep]), abs=1e-12)
        assert out["img_ap"][b] == pytest.approx(average_precision_score(labels[keep], scores[keep], sample_weight=w[b][keep]), abs=1e-12)
    unit = image_bootstrap(scores, labels, 0.6, np.ones((1, len(labels))))
    exact = image_metrics(scores, labels, 0.6)
    for k in ("auroc", "ap", "f1", "precision", "recall"):
        assert unit[f"img_{k}"][0] == pytest.approx(exact[k], abs=1e-12)


@pytest.mark.parametrize("ties", [False, True])
def test_histogram_pixel_metrics_reproduce_exact_metrics(ties):
    maps, masks, _ = _controlled_pixel_data(ties=ties)
    hist = PixelHistograms(maps, masks, threshold=0.4)
    idx = resample_indices(masks.reshape(len(masks), -1).any(1).astype(int), 5, seed=2)
    check = validate_binning(hist, maps, masks, 0.4, idx=idx, n_check=3)
    assert check["ok"] and check["checked_rows"] == 4, check


def test_weighted_pixel_metrics_equal_metrics_of_the_duplicated_dataset():
    """A resample's weighted histograms must equal the exact metrics of the explicit
    dataset with each image repeated as often as it was drawn (regions included)."""
    maps, masks, labels = _controlled_pixel_data(seed=4)
    hist = PixelHistograms(maps, masks, threshold=0.4)
    idx = resample_indices(labels, 3, seed=7)
    w = resample_weights(idx, len(labels))
    got = hist.metrics(w)
    for b in range(3):
        rep = np.repeat(np.arange(len(labels)), w[b].astype(int))
        exact = pixel_metrics(maps[rep], masks[rep], 0.4)
        assert got["pix_auroc"][b] == pytest.approx(exact["auroc"], abs=1e-4)
        assert got["pix_ap"][b] == pytest.approx(exact["ap"], abs=1e-4)
        assert got["aupro"][b] == pytest.approx(exact["aupro"], abs=1e-4)
        assert got["pix_f1"][b] == pytest.approx(exact["f1"], abs=1e-12)  # threshold counts are exact


def test_image_auroc_interval_covers_the_true_value_about_95_percent():
    """Simulation with known AUROC: normals N(0,1), anomalies N(d,1), so AUROC = Phi(d/sqrt 2)."""
    rng = np.random.default_rng(0)
    d, n0, n1, trials, covered = 1.0, 50, 100, 200, 0
    true = norm.cdf(d / np.sqrt(2))
    labels = np.array([0] * n0 + [1] * n1)
    for t in range(trials):
        scores = rng.normal(labels * d, 1.0)
        w = resample_weights(resample_indices(labels, 1000, seed=t), len(labels))
        lo, hi = percentile_interval(image_bootstrap(scores, labels, 0.0, w)["img_auroc"])
        covered += lo <= true <= hi
    assert 0.89 <= covered / trials <= 0.99


def test_paired_difference_and_category_mean():
    a = np.random.default_rng(0).normal(0.9, 0.01, 2000)
    same = paired_difference(a, a)
    assert same["mean_diff"] == 0 and not same["excludes_zero"]
    better = paired_difference(a + 0.05, a)
    assert better["excludes_zero"] and better["ci"][0] > 0
    m = mean_over_categories([{"x": np.ones(5)}, {"x": np.full(5, 3.0)}])
    assert np.all(m["x"] == 2.0)


def test_weighting_is_exact_when_each_distinct_score_has_its_own_bin():
    """Binning is the only approximation: with lossless edges every resample matches
    the exact metrics of the duplicated dataset to rounding error."""
    maps, masks, labels = _controlled_pixel_data(seed=4)
    hist = PixelHistograms(maps, masks, threshold=0.4, edges=np.unique(maps))
    w = resample_weights(resample_indices(labels, 3, seed=7), len(labels))
    got = hist.metrics(w)
    for b in range(3):
        rep = np.repeat(np.arange(len(labels)), w[b].astype(int))
        exact = pixel_metrics(maps[rep], masks[rep], 0.4)
        for key, ek in (("pix_auroc", "auroc"), ("pix_ap", "ap"), ("aupro", "aupro"), ("pix_f1", "f1")):
            assert got[key][b] == pytest.approx(exact[ek], abs=1e-12)
