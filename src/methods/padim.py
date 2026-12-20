"""PaDiM (Defard et al., 2021): one multivariate Gaussian per feature-map
position, fitted on normal images; a test patch's score is its Mahalanobis
distance to the Gaussian at its position."""
from __future__ import annotations

import time
from typing import Callable, Iterable

import torch
import torch.nn.functional as F

from ..common import gaussian_blur
from ..features import Backbone


def fit_gaussians(batches: Callable[[], Iterable[torch.Tensor]], eps: float,
                  chunk: int = 512, position_chunk: int | None = None) -> tuple[torch.Tensor, torch.Tensor]:
    """Per-position mean [P, d] and inverse covariance [P, d, d].

    batches() yields embeddings [B, P, d] and must give the same data on every
    call: the mean is taken in a first pass and the centered covariance in a
    second, both accumulated in float64, so no catastrophic cancellation.
    Inversion runs `chunk` positions at a time to keep GPU memory low. With
    `position_chunk`, covariances are also accumulated that many positions at a
    time (one extra pass over the data per block); each position's arithmetic is
    unchanged, so results equal the single-block computation.
    """
    total, n = None, 0
    for e in batches():
        s = e.double().sum(0)
        total = s if total is None else total + s
        n += e.shape[0]
    if n < 2:
        raise ValueError("need at least two images")
    mean = total / n
    positions, d = mean.shape
    block = positions if position_chunk is None else position_chunk
    precision = None  # allocated at the first inversion, after the data pass (as in the trial)
    eye = torch.eye(d, dtype=torch.float64, device=mean.device)
    for p0 in range(0, positions, block):
        p1 = min(positions, p0 + block)
        cov = torch.zeros(p1 - p0, d, d, dtype=torch.float64, device=mean.device)
        for e in batches():
            x = (e[:, p0:p1].double() - mean[p0:p1]).transpose(0, 1).contiguous()  # [Pc, B, d]
            cov.baddbmm_(x.transpose(1, 2), x)
        e = x = None  # release the last batch before inverting
        cov /= n - 1  # unbiased, as np.cov in the authors' code
        cov += eps * eye
        if precision is None:
            precision = torch.empty(positions, d, d, dtype=torch.float32, device=mean.device)
        for s in range(0, p1 - p0, chunk):
            stop = min(p1 - p0, s + chunk)  # never past the block end
            precision[p0 + s:p0 + stop] = torch.cholesky_inverse(torch.linalg.cholesky(cov[s:stop])).float()
        del cov
    return mean.float(), precision


def mahalanobis(e: torch.Tensor, mean: torch.Tensor, precision: torch.Tensor) -> torch.Tensor:
    """e [B, P, d] -> distances [B, P]."""
    x = (e - mean).transpose(0, 1)  # [P, B, d]
    d2 = (torch.bmm(x, precision) * x).sum(-1)
    return d2.clamp_min(0).sqrt().transpose(0, 1)


class PaDiM:
    primary = "default"

    def __init__(self, cfg: dict, device: torch.device, seed: int, image_size: int, blur_sigma: float):
        self.cfg = cfg
        self.device = device
        self.image_size = image_size
        self.blur_sigma = blur_sigma
        self.backbone = Backbone(cfg["backbone"], cfg["layers"]).to(device)
        total = sum(self.backbone.channels)
        g = torch.Generator().manual_seed(seed)
        self.channel_idx = torch.randperm(total, generator=g)[: cfg["n_dims"]].sort().values.to(device)
        self._set_layer_index()
        self.mean = self.precision = None
        self.grid = None

    def _set_layer_index(self) -> None:
        """Split the sorted channel_idx into each layer's local channel indices, so the
        kept channels are selected before upsampling (review finding methods-1). Nearest
        upsampling treats channels independently, so the embedding is bitwise the same
        as concatenating every channel and then selecting; only memory drops."""
        idx, start, self.layer_idx = self.channel_idx, 0, []
        for c in self.backbone.channels:
            self.layer_idx.append(idx[(idx >= start) & (idx < start + c)] - start)
            start += c

    @torch.inference_mode()
    def _embed(self, x: torch.Tensor) -> torch.Tensor:
        """uint8 images [B, 3, H, W] -> embeddings [B, P, d]. Deeper layers are
        upsampled to layer1's grid by nearest neighbour, as in the authors' code."""
        feats = self.backbone(x)
        names = self.backbone.layers
        size = feats[names[0]].shape[-2:]
        parts = []
        for i, (name, li) in enumerate(zip(names, self.layer_idx)):
            if len(li):
                f = feats[name].index_select(1, li)
                parts.append(f if i == 0 else F.interpolate(f, size=size, mode="nearest"))
        self.grid = (int(size[0]), int(size[1]))
        e = torch.cat(parts, 1)
        return e.flatten(2).transpose(1, 2)

    def fit(self, train, val, workdir, log) -> dict:
        bs = self.cfg["batch_size"]

        def batches():
            for s in range(0, len(train), bs):
                yield self._embed(torch.from_numpy(train[s:s + bs]).to(self.device))

        t0 = time.perf_counter()
        with torch.inference_mode():
            # More than 128 dims: accumulate covariances in blocks of 512 positions so the
            # float64 matrices (1.3 GB for 200 dims) never exist all at once.
            block = None if self.cfg["n_dims"] <= 128 else 512
            self.mean, self.precision = fit_gaussians(batches, self.cfg["eps"], self.cfg["inverse_chunk"], block)
        torch.cuda.synchronize()
        log(f"fitted {self.mean.shape[0]} Gaussians of dimension {self.mean.shape[1]} "
            f"from {len(train)} images in {time.perf_counter() - t0:.1f}s")
        return {"n_train": len(train), "positions": int(self.mean.shape[0]),
                "dims": int(self.mean.shape[1]), "grid": list(self.grid),
                "channels_total": sum(self.backbone.channels)}

    @torch.inference_mode()
    def predict_batch(self, x: torch.Tensor) -> dict:
        d = mahalanobis(self._embed(x), self.mean, self.precision)
        h, w = self.grid
        maps = F.interpolate(d.reshape(-1, 1, h, w), size=(self.image_size, self.image_size),
                             mode="bilinear", align_corners=False)
        maps = gaussian_blur(maps, self.blur_sigma)[:, 0]
        return {"default": (maps.flatten(1).amax(1), maps)}

    def state(self) -> dict:
        return {"mean": self.mean.cpu(), "precision": self.precision.cpu(),
                "channel_idx": self.channel_idx.cpu(), "grid": list(self.grid)}

    def load_state(self, s: dict) -> None:
        self.mean = s["mean"].to(self.device)
        self.precision = s["precision"].to(self.device)
        self.channel_idx = s["channel_idx"].to(self.device)
        self._set_layer_index()
        self.grid = tuple(s["grid"])

    def size_bytes(self) -> int:
        return self.mean.numel() * 4 + self.precision.numel() * 4
