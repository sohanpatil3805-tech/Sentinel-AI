"""Stage-5 analysis helpers, on synthetic data only (no VisA file, no test data)."""
import numpy as np
from scipy.ndimage import gaussian_filter

from src.final_analysis import BinnedPro, binned_aupro_256, robustness, threshold_edges
from src.metrics import pixel_metrics


def _synthetic(seed=0, n=30, size=64):
    rng = np.random.default_rng(seed)
    maps = gaussian_filter(rng.random((n, size, size)), (0, 2, 2)).astype(np.float32)
    masks = np.zeros((n, size, size), bool)
    for i in range(n // 2):
        y, x = rng.integers(5, size - 15, 2)
        masks[i, y:y + rng.integers(3, 10), x:x + rng.integers(3, 10)] = True
        maps[i][masks[i]] += rng.uniform(0.05, 0.3)
    return maps, masks


def test_binned_aupro_matches_exact_aupro():
    maps, masks = _synthetic()
    exact = pixel_metrics(maps, masks, 0.5)["aupro"]
    got = binned_aupro_256(maps, masks, threshold_edges(maps, masks))
    assert abs(got["aupro"] - exact) < 1e-3
    assert got["n_regions"] == pixel_metrics(maps, masks, 0.5)["n_regions"]
    assert got["max_fpr_covered"] > 0.3


def test_binned_pro_is_invariant_to_how_pixels_are_split_into_images():
    maps, masks = _synthetic(seed=1)
    edges = threshold_edges(maps, masks)
    a = binned_aupro_256(maps, masks, edges)["aupro"]
    acc = BinnedPro(edges)  # same pixels, defect-free images added as one block
    for m, k in zip(maps, masks):
        if k.any():
            acc.add(m, k)
    free = ~masks.reshape(len(masks), -1).any(1)
    acc.add(maps[free].reshape(-1, maps.shape[2]), masks[free].reshape(-1, masks.shape[2]))
    assert abs(acc.aupro()["aupro"] - a) < 1e-12


def test_robustness_rule_requires_mutual_inclusion():
    a = {"m": {"value": 0.90, "ci": (0.88, 0.92)}}
    assert robustness(a, {"m": {"value": 0.91, "ci": (0.89, 0.93)}})["m"]["agree"]
    assert not robustness(a, {"m": {"value": 0.95, "ci": (0.93, 0.97)}})["m"]["agree"]
    assert not robustness(a, {"m": {"value": 0.91, "ci": (0.905, 0.915)}})["m"]["agree"]  # 0.90 outside the 10-cat CI
