import numpy as np
import pytest
import torch
from scipy.ndimage import gaussian_filter
from scipy.spatial.distance import mahalanobis as scipy_mahalanobis

from src.common import gaussian_blur, gaussian_kernel1d
from src.methods.padim import fit_gaussians, mahalanobis
from src.methods.patchcore import greedy_coreset, nearest_neighbor_distances, rows_in_range


def test_gaussian_blur_matches_scipy_away_from_borders():
    x = torch.rand(2, 1, 80, 80, generator=torch.Generator().manual_seed(0))
    ours = gaussian_blur(x, 4.0)[:, 0].numpy()
    ref = np.stack([gaussian_filter(m.numpy().astype(np.float64), 4.0) for m in x[:, 0]])
    assert ours.shape == ref.shape
    assert np.allclose(ours[:, 20:-20, 20:-20], ref[:, 20:-20, 20:-20], atol=1e-5)
    assert gaussian_kernel1d(4.0).numel() == 33  # scipy's radius int(4 * 4 + 0.5) = 16
    flat = torch.full((1, 1, 40, 40), 3.0)
    assert torch.allclose(gaussian_blur(flat, 4.0), flat)


def test_fit_gaussians_matches_numpy_cov():
    g = torch.Generator().manual_seed(0)
    data = torch.randn(37, 5, 4, generator=g) * 3 + 10  # [images, positions, dims], offset mean
    batches = lambda: (data[s:s + 8] for s in range(0, len(data), 8))
    mean, precision = fit_gaussians(batches, eps=0.01)
    for p in range(5):
        x = data[:, p].double().numpy()
        cov = np.cov(x, rowvar=False) + 0.01 * np.eye(4)
        assert np.allclose(mean[p].numpy(), x.mean(0), atol=1e-5)
        assert np.allclose(precision[p].double().numpy(), np.linalg.inv(cov), rtol=1e-4, atol=1e-6)
    _, chunked = fit_gaussians(batches, eps=0.01, chunk=2)  # inversion 2 positions at a time
    assert torch.equal(chunked, precision)
    q = torch.randn(3, 5, 4, generator=g) + 10
    d = mahalanobis(q, mean, precision)
    for b in range(3):
        for p in range(5):
            ref = scipy_mahalanobis(q[b, p].numpy(), mean[p].numpy(), precision[p].double().numpy())
            assert d[b, p].item() == pytest.approx(ref, rel=1e-4)


def _naive_coreset(x: np.ndarray, n_select: int, start: np.ndarray) -> list[int]:
    dist = lambda c: np.sqrt(((x - c) ** 2).sum(1))
    min_d = np.mean([dist(x[s]) for s in start], axis=0)
    out = []
    for _ in range(n_select):
        i = int(np.argmax(min_d))
        out.append(i)
        min_d = np.minimum(min_d, dist(x[i]))
    return out


def test_greedy_coreset_matches_naive():
    x = torch.randn(400, 8, generator=torch.Generator().manual_seed(1)).double()
    sel = greedy_coreset(x, 40, n_start=5, seed=3)
    start = torch.randperm(400, generator=torch.Generator().manual_seed(3))[:5].numpy()
    assert sel.tolist() == _naive_coreset(x.numpy(), 40, start)
    assert len(set(sel.tolist())) == 40


def test_coreset_covers_clusters():
    # Five tight clusters: five selected points must land in five different clusters.
    g = torch.Generator().manual_seed(0)
    centers = torch.randn(5, 16, generator=g) * 50
    x = (centers.repeat_interleave(100, 0) + torch.randn(500, 16, generator=g)).float()
    sel = greedy_coreset(x, 5, n_start=10, seed=0)
    assert len(set((sel // 100).tolist())) == 5
    x16 = (x / x.pow(2).sum(1).mean().sqrt()).half()  # float16 path, scaled as in PatchCore.fit
    assert len(set((greedy_coreset(x16, 5, n_start=10, seed=0) // 100).tolist())) == 5


def test_nearest_neighbor_distances_match_cdist():
    g = torch.Generator().manual_seed(0)
    q, bank = torch.randn(70, 12, generator=g), torch.randn(300, 12, generator=g)
    ref = torch.cdist(q.double(), bank.double()).min(1).values
    for chunk_bytes in (4 * 300 * 7, 1 << 30):  # 7-row chunks and a single chunk
        ours = nearest_neighbor_distances(q, bank, max_chunk_bytes=chunk_bytes)
        assert torch.allclose(ours.double(), ref, atol=1e-5)


def test_rows_in_range_gathers_each_selected_row_once():
    rng = np.random.default_rng(0)
    selected = np.sort(rng.choice(1000, 100, replace=False))
    gathered = []
    for start in range(0, 1000, 96):  # batches of 96 rows, last one partial
        end = min(1000, start + 96)
        gathered += (rows_in_range(selected, start, end) + start).tolist()
    assert gathered == selected.tolist()


def test_row_sq_norms_matches_full_reduction_without_full_temporary():
    from src.methods.patchcore import row_sq_norms
    x = torch.randn(1000, 24, generator=torch.Generator().manual_seed(0))
    assert torch.equal(row_sq_norms(x, chunk_rows=64), x.pow(2).sum(1))  # bit-identical per row
