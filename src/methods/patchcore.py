"""PatchCore (Roth et al., CVPR 2022).

A memory bank holds locally aggregated patch features of normal images,
subsampled by greedy k-center coreset selection. A test patch's score is its
distance to the nearest bank entry.

Features follow the widely used anomalib implementation: layer2 and layer3,
each averaged over 3x3 neighbourhoods, layer3 upsampled bilinearly to layer2's
grid, concatenated. Scoring follows the authors' code: nearest-neighbour
distance (k = 1), image score = maximum patch score, map upsampled bilinearly
and Gaussian-smoothed.

Memory: features of all training patches would not fit in 6 GB, so the coreset
is chosen on 128-dimensional random projections (float16), and a second pass
re-extracts full features for the selected patches only.
"""
from __future__ import annotations

import time

import numpy as np
import torch
import torch.nn.functional as F

from ..common import MB, gaussian_blur
from ..features import Backbone


def greedy_coreset(features: torch.Tensor, n_select: int, n_start: int = 10, seed: int = 0,
                   log=None) -> torch.Tensor:
    """Approximate greedy k-center selection, as in the authors' code.

    Each point's distance to the selected set starts as its mean distance to
    `n_start` random points; then the farthest point is added repeatedly.
    features: [N, d], float16 or float32. Returns indices in selection order.
    """
    n = features.shape[0]
    n_select = min(n_select, n)
    acc = torch.float64 if features.dtype == torch.float64 else torch.float32
    sq = torch.empty(n, dtype=acc, device=features.device)
    step = 1 << 16  # chunked: no full-precision copy of all features at once
    for s in range(0, n, step):
        sq[s:s + step] = features[s:s + step].to(acc).pow(2).sum(1)
    g = torch.Generator().manual_seed(seed)
    start = torch.randperm(n, generator=g)[: min(n_start, n)].to(features.device)
    dots = (features @ features[start].T).to(acc)
    min_dist = (sq[:, None] + sq[start][None, :] - 2 * dots).clamp_min_(0).sqrt_().mean(1)
    del dots
    selected = torch.empty(n_select, dtype=torch.long, device=features.device)
    t0 = time.perf_counter()
    for i in range(n_select):
        # No host-device synchronisation in this loop: indices stay on the device.
        idx = torch.argmax(min_dist).view(1)
        selected[i:i + 1] = idx
        c = features.index_select(0, idx)
        d2 = sq - 2 * (features @ c.T).squeeze(1).to(acc) + sq.index_select(0, idx)
        torch.minimum(min_dist, d2.clamp_min_(0).sqrt_(), out=min_dist)
        if log is not None and (i + 1) % 20000 == 0:
            log(f"coreset {i + 1}/{n_select} ({time.perf_counter() - t0:.0f}s)")
    return selected


def row_sq_norms(x: torch.Tensor, chunk_rows: int = 8192) -> torch.Tensor:
    """Squared norm of every row without a full-size temporary: x.pow(2) on a
    489 MB memory bank would allocate another 489 MB (charged to system commit
    on Windows). Each row is reduced exactly as x.pow(2).sum(1) would."""
    out = torch.empty(x.shape[0], dtype=x.dtype, device=x.device)
    for s in range(0, x.shape[0], chunk_rows):
        out[s:s + chunk_rows] = x[s:s + chunk_rows].pow(2).sum(1)
    return out


def nearest_neighbor_distances(queries: torch.Tensor, bank: torch.Tensor, bank_sq: torch.Tensor | None = None,
                               max_chunk_bytes: int = 256 * MB) -> torch.Tensor:
    """Euclidean distance from each query row to its nearest bank row, in
    float32. Queries are processed in chunks so the distance matrix stays small."""
    if bank_sq is None:
        bank_sq = row_sq_norms(bank)
    q_sq = queries.pow(2).sum(1)
    chunk = max(1, int(max_chunk_bytes // (4 * bank.shape[0])))
    out = torch.empty(queries.shape[0], dtype=torch.float32, device=queries.device)
    for s in range(0, queries.shape[0], chunk):
        d2 = torch.addmm(bank_sq.unsqueeze(0), queries[s:s + chunk], bank.T, beta=1, alpha=-2)
        out[s:s + chunk] = (d2.amin(1) + q_sq[s:s + chunk]).clamp_min_(0).sqrt_()
    return out


def reweighted_image_scores(queries: torch.Tensor, patch_scores: torch.Tensor, bank: torch.Tensor,
                            bank_sq: torch.Tensor, b: int = 9) -> torch.Tensor:
    """Image scores with the PatchCore paper's reweighting (Roth et al. 2022, eq. 7).

    queries [B, P, D] patch features and patch_scores [B, P] (nearest-neighbour
    distances). For each image, m_test* is its highest-scoring patch, s* that
    score, m* its nearest bank entry, and N_b(m*) the b nearest bank entries of m*
    (m* itself first). Then
    s = (1 - exp||m_test* - m*|| / sum over m in N_b(m*) of exp||m_test* - m||) * s*,
    i.e. 1 minus the softmax weight of m* over those distances, times s*.
    """
    s_star, j = patch_scores.max(1)
    q = queries[torch.arange(len(queries), device=queries.device), j]  # [B, D]
    q_sq = q.pow(2).sum(1, keepdim=True)
    m_idx = torch.addmm(bank_sq.unsqueeze(0), q, bank.T, beta=1, alpha=-2).add_(q_sq).argmin(1)  # m*
    m = bank[m_idx]
    d2m = torch.addmm(bank_sq.unsqueeze(0), m, bank.T, beta=1, alpha=-2).add_(m.pow(2).sum(1, keepdim=True))
    d2m.scatter_(1, m_idx.unsqueeze(1), float("-inf"))  # m* ranks first even under rounding
    support = d2m.topk(min(b, len(bank)), dim=1, largest=False).indices  # N_b(m*), m* first
    dist = (q.unsqueeze(1) - bank[support]).pow(2).sum(-1).clamp_min(0).sqrt()  # [B, b]
    return (1 - torch.softmax(dist, dim=1)[:, 0]) * s_star


def rows_in_range(sorted_idx: np.ndarray, start: int, end: int) -> np.ndarray:
    """Global row indices in [start, end), shifted to be local to that range."""
    lo, hi = np.searchsorted(sorted_idx, [start, end])
    return sorted_idx[lo:hi] - start


class PatchCore:
    """Settings beyond the trial's (defaults reproduce it exactly):
    neighbourhood (3): size of the local average pooling;
    image_scoring ("nn"): "nn" = max patch score, "reweighted" = paper eq. 7 with
    b = 9, "both" = report both from one fitted bank (variants "default" and "reweighted")."""

    def __init__(self, cfg: dict, device: torch.device, seed: int, image_size: int, blur_sigma: float):
        self.cfg = cfg
        self.neighbourhood = int(cfg.get("neighbourhood", 3))
        self.image_scoring = cfg.get("image_scoring", "nn")
        if self.image_scoring not in ("nn", "reweighted", "both") or self.neighbourhood % 2 == 0:
            raise ValueError(f"bad PatchCore settings: {cfg}")
        self.primary = "reweighted" if self.image_scoring == "reweighted" else "default"
        self.device = device
        self.seed = seed
        self.image_size = image_size
        self.blur_sigma = blur_sigma
        self.backbone = Backbone(cfg["backbone"], cfg["layers"]).to(device)
        self.dim = sum(self.backbone.channels)
        self.bank = self.bank_sq = None
        self.grid = None

    @torch.inference_mode()
    def _embed(self, x: torch.Tensor) -> torch.Tensor:
        """uint8 images [B, 3, H, W] -> patch features [B, D, h, w]."""
        feats = self.backbone(x)
        k = self.neighbourhood
        parts = [F.avg_pool2d(feats[name], k, 1, k // 2) for name in self.backbone.layers]
        size = parts[0].shape[-2:]
        parts = [parts[0]] + [F.interpolate(p, size=size, mode="bilinear", align_corners=False)
                              for p in parts[1:]]
        self.grid = (int(size[0]), int(size[1]))
        return torch.cat(parts, 1)

    @staticmethod
    def _flat(e: torch.Tensor) -> torch.Tensor:
        return e.permute(0, 2, 3, 1).reshape(-1, e.shape[1])

    def _batch(self, images, s):
        return torch.from_numpy(images[s:s + self.cfg["batch_size"]]).to(self.device)

    @torch.inference_mode()
    def fit(self, train, val, workdir, log) -> dict:
        cfg, n, bs = self.cfg, len(train), self.cfg["batch_size"]
        g = torch.Generator().manual_seed(self.seed)
        proj = (torch.randn(self.dim, cfg["proj_dim"], generator=g) / cfg["proj_dim"] ** 0.5).to(self.device)

        # Pass 1: random projections of every training patch.
        t0 = time.perf_counter()
        projected, hw, center, scale = None, 0, None, None
        for s in range(0, n, bs):
            f = self._flat(self._embed(self._batch(train, s)))
            p = f @ proj
            if projected is None:
                hw = self.grid[0] * self.grid[1]
                projected = torch.empty(n * hw, cfg["proj_dim"], dtype=torch.float16, device=self.device)
                # A common shift and scale leave the coreset unchanged. Centring on the
                # first batch and scaling it to unit mean squared norm keeps float16
                # dot products precise and far from overflow.
                center = p.mean(0)
                scale = (p - center).pow(2).sum(1).mean().sqrt()
            projected[s * hw:s * hw + f.shape[0]] = ((p - center) / scale).half()
        del f, p
        torch.cuda.synchronize()
        t_extract = time.perf_counter() - t0
        n_patches = n * hw
        n_select = int(n_patches * cfg["coreset_ratio"])
        log(f"pass 1: {n_patches} patches from {n} images in {t_extract:.1f}s; "
            f"projected features {projected.numel() * 2 / MB:.0f} MB; selecting {n_select}")

        t0 = time.perf_counter()
        selected = greedy_coreset(projected, n_select, cfg["n_start"], self.seed, log)
        torch.cuda.synchronize()
        t_coreset = time.perf_counter() - t0
        del projected
        torch.cuda.empty_cache()  # release the cached projection buffer before the bank is allocated
        log(f"coreset selected in {t_coreset:.1f}s")

        # Pass 2: full-dimension features of the selected patches only.
        t0 = time.perf_counter()
        order = np.sort(selected.cpu().numpy())
        if np.unique(order).size != n_select:
            raise RuntimeError("coreset selected a patch twice")
        bank = torch.empty(n_select, self.dim, device=self.device)
        filled = 0
        for s in range(0, n, bs):
            local = rows_in_range(order, s * hw, min(n, s + bs) * hw)
            if local.size == 0:
                continue
            f = self._flat(self._embed(self._batch(train, s)))
            bank[filled:filled + local.size] = f[torch.from_numpy(local).to(self.device)]
            filled += local.size
            del f
        if filled != n_select:
            raise RuntimeError(f"gathered {filled} of {n_select} coreset patches")
        self.bank = bank
        self.bank_sq = row_sq_norms(bank)
        torch.cuda.synchronize()
        t_gather = time.perf_counter() - t0
        log(f"memory bank {n_select} x {self.dim} = {self.size_bytes() / MB:.1f} MB (pass 2 {t_gather:.1f}s)")
        return {"n_train": n, "patches_total": n_patches, "bank_patches": n_select, "dim": self.dim,
                "bank_mb": round(self.size_bytes() / MB, 1), "grid": list(self.grid),
                "extract_seconds": round(t_extract, 2), "coreset_seconds": round(t_coreset, 2),
                "gather_seconds": round(t_gather, 2)}

    @torch.inference_mode()
    def predict_batch(self, x: torch.Tensor) -> dict:
        e = self._embed(x)
        b, _, h, w = e.shape
        q = self._flat(e)
        d = nearest_neighbor_distances(q, self.bank, self.bank_sq, self.cfg["nn_chunk_mb"] * MB).view(b, 1, h, w)
        maps = F.interpolate(d, size=(self.image_size, self.image_size), mode="bilinear", align_corners=False)
        maps = gaussian_blur(maps, self.blur_sigma)[:, 0]
        out = {}
        if self.image_scoring in ("nn", "both"):
            out["default"] = (d.flatten(1).amax(1), maps)
        if self.image_scoring in ("reweighted", "both"):
            out["reweighted"] = (reweighted_image_scores(q.view(b, h * w, -1), d.flatten(1), self.bank,
                                                         self.bank_sq), maps)
        return out

    def state(self) -> dict:
        return {"bank": self.bank.cpu(), "grid": list(self.grid)}

    def load_state(self, s: dict) -> None:
        self.bank = s["bank"].to(self.device)
        self.bank_sq = row_sq_norms(self.bank)
        self.grid = tuple(s["grid"])

    def size_bytes(self) -> int:
        return self.bank.numel() * 4
