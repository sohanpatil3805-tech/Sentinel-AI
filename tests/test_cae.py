import numpy as np
import pytest
import torch

from src.config import method_config
from src.methods.cae import CAE, CAENet, ssim_map


def test_cae_shapes_and_bottleneck():
    net = CAENet(32, 128).eval()
    x = torch.rand(2, 3, 256, 256)
    with torch.no_grad():
        z, y = net.encoder(x), net(x)
    assert z.shape == (2, 128, 8, 8)
    assert y.shape == x.shape and 0 <= y.min() and y.max() <= 1


def _ssim_direct(x: np.ndarray, y: np.ndarray, i: int, j: int, window=11, sigma=1.5) -> float:
    """SSIM at one interior pixel from an explicit 2D Gaussian window."""
    r = window // 2
    g = np.exp(-0.5 * ((np.arange(window) - r) / sigma) ** 2)
    w = np.outer(g, g) / np.outer(g, g).sum()
    px, py = x[i - r:i + r + 1, j - r:j + r + 1], y[i - r:i + r + 1, j - r:j + r + 1]
    mx, my = (w * px).sum(), (w * py).sum()
    vx, vy = (w * px * px).sum() - mx ** 2, (w * py * py).sum() - my ** 2
    cxy = (w * px * py).sum() - mx * my
    c1, c2 = 0.01 ** 2, 0.03 ** 2
    return ((2 * mx * my + c1) * (2 * cxy + c2)) / ((mx ** 2 + my ** 2 + c1) * (vx + vy + c2))


def test_ssim_map_matches_direct_window():
    g = torch.Generator().manual_seed(0)
    x = torch.rand(1, 1, 40, 40, generator=g, dtype=torch.float64)
    y = (x + 0.1 * torch.randn(1, 1, 40, 40, generator=g, dtype=torch.float64)).clamp(0, 1)
    m = ssim_map(x, y)
    assert m.shape == x.shape
    for i, j in [(10, 10), (20, 25), (30, 14)]:
        assert m[0, 0, i, j].item() == pytest.approx(_ssim_direct(x[0, 0].numpy(), y[0, 0].numpy(), i, j), abs=1e-9)
    assert torch.allclose(ssim_map(x, x), torch.ones_like(x))
    noisier = (x + 0.3 * torch.randn(1, 1, 40, 40, generator=g, dtype=torch.float64)).clamp(0, 1)
    assert ssim_map(x, noisier).mean() < m.mean() < 1


def test_cae_predict_and_reconstruct_on_cpu():
    m = CAE(method_config("cae"), torch.device("cpu"), seed=0, image_size=256, blur_sigma=4.0)
    m.model.eval()
    x = (torch.rand(2, 3, 256, 256, generator=torch.Generator().manual_seed(0)) * 255).to(torch.uint8)
    out = m.predict_batch(x)
    assert set(out) == {"ssim", "l2"}
    for scores, maps in out.values():
        assert scores.shape == (2,) and maps.shape == (2, 256, 256)
        assert torch.all(scores >= maps.flatten(1).mean(1))  # mean of the top 1% >= overall mean
        assert torch.all(scores <= maps.flatten(1).amax(1) + 1e-6)
    rec = m.reconstruct(x)
    assert rec.dtype == np.uint8 and rec.shape == (2, 3, 256, 256)


def test_training_state_from_other_settings_is_set_aside(tmp_path):
    cfg = {**method_config("cae"), "iterations": 2, "eval_every": 1, "batch_size": 2}
    torch.save({"config": {**cfg, "batch_size": 16}}, tmp_path / "train_state.pt")  # left by a failed run
    m = CAE(cfg, torch.device("cpu"), seed=0, image_size=32, blur_sigma=4.0)
    imgs = (np.random.default_rng(0).random((6, 3, 32, 32)) * 255).astype(np.uint8)
    messages = []
    info = m.fit(imgs[:4], imgs[4:], tmp_path, messages.append)
    assert (tmp_path / "train_state.other_settings.pt").exists()
    assert any("other settings" in s for s in messages)
    assert info["iterations"] == 2 and info["resumed_from_iteration"] == 0 and len(info["history"]) == 2
