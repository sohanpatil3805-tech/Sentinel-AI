"""Convolutional autoencoder (CAE) trained from scratch on normal images.

Encoder: five stride-2 stages (256 -> 8 pixels), each a 4x4 stride-2 conv and a
3x3 conv with batch norm and LeakyReLU, then a linear 3x3 conv to an 8x8x128
bottleneck. There are no skip connections, so the decoder cannot copy the
input. Decoder: nearest-neighbour upsampling and two 3x3 convs per stage (no
transposed convs, so no checkerboard artifacts), sigmoid output.

Loss: MSE + (1 - SSIM), after Bergmann et al., VISAPP 2019. It is computed in
float32 even when the network runs in mixed precision.

Anomaly maps, both smoothed with the same Gaussian as the other methods:
  "ssim" (the reported result): 1 - SSIM(input, reconstruction), mean over RGB;
  "l2" (secondary readout): squared error, mean over RGB.
Image score: mean of the top 1% of map pixels.
"""
from __future__ import annotations

import os
import time
from pathlib import Path

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F

from ..common import atomic_torch_save, gaussian_blur


def _conv(cin: int, cout: int, k: int, s: int, p: int) -> nn.Sequential:
    return nn.Sequential(nn.Conv2d(cin, cout, k, s, p, bias=False), nn.BatchNorm2d(cout),
                         nn.LeakyReLU(0.2, inplace=True))


class CAENet(nn.Module):
    def __init__(self, base: int = 32, latent: int = 128):
        super().__init__()
        layers, cin = [], 3
        for c in (base, base * 2, base * 4, base * 8, base * 8):
            layers += [_conv(cin, c, 4, 2, 1), _conv(c, c, 3, 1, 1)]
            cin = c
        layers.append(nn.Conv2d(cin, latent, 3, 1, 1))
        self.encoder = nn.Sequential(*layers)
        layers, cin = [_conv(latent, base * 8, 3, 1, 1)], base * 8
        for c in (base * 8, base * 4, base * 2, base, base):
            layers += [nn.Upsample(scale_factor=2, mode="nearest"), _conv(cin, c, 3, 1, 1), _conv(c, c, 3, 1, 1)]
            cin = c
        layers += [nn.Conv2d(cin, 3, 3, 1, 1), nn.Sigmoid()]
        self.decoder = nn.Sequential(*layers)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return self.decoder(self.encoder(x))


def ssim_map(x: torch.Tensor, y: torch.Tensor, window: int = 11, sigma: float = 1.5,
             data_range: float = 1.0) -> torch.Tensor:
    """Per-channel SSIM map [B, C, H, W] (Wang et al., 2004) with a Gaussian
    window; reflect padding keeps the input size."""
    c = x.shape[1]
    r = window // 2
    k = torch.exp(-0.5 * ((torch.arange(window, device=x.device, dtype=x.dtype) - r) / sigma) ** 2)
    k = k / k.sum()
    stacked = torch.cat([x, y, x * x, y * y, x * y], 1)
    n = stacked.shape[1]
    t = F.pad(stacked, (r, r, r, r), mode="reflect")
    t = F.conv2d(t, k.view(1, 1, 1, -1).repeat(n, 1, 1, 1), groups=n)
    t = F.conv2d(t, k.view(1, 1, -1, 1).repeat(n, 1, 1, 1), groups=n)
    mx, my, mxx, myy, mxy = t.split(c, 1)
    vx, vy, cxy = mxx - mx * mx, myy - my * my, mxy - mx * my
    c1, c2 = (0.01 * data_range) ** 2, (0.03 * data_range) ** 2
    return ((2 * mx * my + c1) * (2 * cxy + c2)) / ((mx * mx + my * my + c1) * (vx + vy + c2))


class CAE:
    primary = "ssim"

    def __init__(self, cfg: dict, device: torch.device, seed: int, image_size: int, blur_sigma: float):
        self.cfg = cfg
        self.device = device
        self.seed = seed
        self.image_size = image_size
        self.blur_sigma = blur_sigma
        self.amp = bool(cfg["amp"]) and device.type == "cuda"
        torch.manual_seed(seed)
        self.model = CAENet(cfg["base_channels"], cfg["latent_channels"]).to(device)

    def _forward(self, x: torch.Tensor) -> torch.Tensor:
        with torch.autocast(self.device.type, dtype=torch.float16, enabled=self.amp):
            return self.model(x)

    def _loss(self, recon: torch.Tensor, x: torch.Tensor) -> torch.Tensor:
        recon = recon.float()
        ssim = ssim_map(recon, x, self.cfg["ssim_window"], self.cfg["ssim_sigma"]).mean()
        return F.mse_loss(recon, x) + (1.0 - ssim)

    def _gpu_peak_mb(self) -> float:
        return torch.cuda.max_memory_allocated() / 2**20 if self.device.type == "cuda" else 0.0

    def _to_device(self, images_uint8: np.ndarray) -> torch.Tensor:
        return torch.from_numpy(images_uint8).to(self.device).float() / 255.0

    @torch.no_grad()
    def _val_loss(self, val: np.ndarray) -> float:
        self.model.eval()
        total = 0.0
        bs = self.cfg["batch_size"]
        for s in range(0, len(val), bs):
            x = self._to_device(val[s:s + bs])
            total += self._loss(self._forward(x), x).item() * len(x)
        self.model.train()
        return total / len(val)

    def fit(self, train, val, workdir, log) -> dict:
        cfg, bs, iters = self.cfg, self.cfg["batch_size"], self.cfg["iterations"]
        state_path = Path(workdir) / "train_state.pt"
        model = self.model
        model.train()
        opt = torch.optim.Adam(model.parameters(), lr=cfg["lr"])
        sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, T_max=iters, eta_min=cfg["min_lr"])
        scaler = torch.amp.GradScaler(self.device.type, enabled=self.amp)
        gen = torch.Generator().manual_seed(self.seed)
        it, history, elapsed_before = 0, [], 0.0
        st = torch.load(state_path, map_location="cpu", weights_only=True) if state_path.exists() else None
        if st is not None and st["config"] != cfg:
            # Settings were changed on purpose (for example after a memory failure): the old
            # in-progress state cannot be continued. Keep it aside and train from scratch.
            stale = state_path.with_name("train_state.other_settings.pt")
            os.replace(state_path, stale)
            log(f"{state_path.name} was made with other settings ({st['config']}); moved it to {stale.name} "
                "and starting the fit from scratch")
            st = None
        if st is not None:
            model.load_state_dict(st["model"])
            opt.load_state_dict(st["opt"])
            sched.load_state_dict(st["sched"])
            scaler.load_state_dict(st["scaler"])
            gen.set_state(st["gen"])
            it, history, elapsed_before = st["iteration"], st["history"], st["elapsed"]
            log(f"resuming training at iteration {it}")

        # Batches are copied from host memory each step (1.5 MB at batch 8) rather than
        # keeping the whole training set on the GPU, where it would also be charged
        # to the Windows commit.
        n = len(train)
        if n < bs:
            raise ValueError(f"{n} training images is fewer than one batch of {bs}")
        n_params = sum(p.numel() for p in model.parameters())
        log(f"CAE {n_params / 1e6:.2f}M parameters; {iters} iterations of batch {bs} "
            f"({iters * bs / n:.0f} epochs), mixed precision {self.amp}")

        t0, it_start = time.perf_counter(), it
        running, running_n = torch.zeros((), device=self.device), 0
        while it < iters:
            perm = torch.randperm(n, generator=gen).numpy()
            for s in range(0, n - bs + 1, bs):  # incomplete last batch dropped
                x = self._to_device(train[np.sort(perm[s:s + bs])])
                loss = self._loss(self._forward(x), x)
                opt.zero_grad(set_to_none=True)
                scaler.scale(loss).backward()
                scaler.step(opt)
                scaler.update()
                sched.step()
                running += loss.detach()
                running_n += 1
                it += 1
                if it % cfg["eval_every"] == 0 or it == iters:
                    train_loss = (running / running_n).item()
                    running.zero_()
                    running_n = 0
                    val_loss = self._val_loss(val)
                    elapsed = elapsed_before + time.perf_counter() - t0
                    history.append({"iteration": it, "train_loss": round(train_loss, 5),
                                    "val_loss": round(val_loss, 5), "seconds": round(elapsed, 1)})
                    log(f"iter {it}/{iters}: train loss {train_loss:.4f}, held-out normal loss {val_loss:.4f}, "
                        f"{elapsed:.0f}s, GPU peak {self._gpu_peak_mb():.0f} MB allocated")
                    atomic_torch_save({"config": cfg, "model": model.state_dict(), "opt": opt.state_dict(),
                                       "sched": sched.state_dict(), "scaler": scaler.state_dict(),
                                       "gen": gen.get_state(), "iteration": it, "history": history,
                                       "elapsed": elapsed}, state_path)
                if it >= iters:
                    break
        model.eval()
        session = time.perf_counter() - t0
        return {"n_train": n, "params": n_params, "iterations": iters, "batch_size": bs,
                "epochs": round(iters * bs / n, 1), "amp": self.amp,
                "train_seconds_total": round(elapsed_before + session, 1),
                # includes the periodic held-out evaluations and state saves
                "ms_per_iteration": round(1000 * session / max(1, it - it_start), 1),
                "resumed_from_iteration": it_start, "history": history}

    @torch.inference_mode()
    def predict_batch(self, x_uint8: torch.Tensor) -> dict:
        x = x_uint8.float() / 255.0
        recon = self._forward(x).float()
        ssim = ssim_map(x, recon, self.cfg["ssim_window"], self.cfg["ssim_sigma"]).mean(1, keepdim=True)
        maps_ssim = gaussian_blur(1.0 - ssim, self.blur_sigma)[:, 0]
        maps_l2 = gaussian_blur((x - recon).pow(2).mean(1, keepdim=True), self.blur_sigma)[:, 0]
        k = max(1, int(round(self.cfg["top_fraction"] * maps_ssim[0].numel())))

        def top_mean(m):
            return m.flatten(1).topk(k, dim=1).values.mean(1)

        return {"ssim": (top_mean(maps_ssim), maps_ssim), "l2": (top_mean(maps_l2), maps_l2)}

    @torch.inference_mode()
    def reconstruct(self, x_uint8: torch.Tensor) -> np.ndarray:
        recon = self._forward(x_uint8.float() / 255.0).float().clamp(0, 1)
        return (recon * 255).round().to(torch.uint8).cpu().numpy()

    def state(self) -> dict:
        return {"model": {k: v.cpu() for k, v in self.model.state_dict().items()}}

    def load_state(self, s: dict) -> None:
        self.model.load_state_dict(s["model"])
        self.model.eval()

    def size_bytes(self) -> int:
        return sum(t.numel() * t.element_size() for t in self.model.state_dict().values())
