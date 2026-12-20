"""Synthetic defects on held-out normal images: a VALIDATION PROXY for model selection.

VisA's one-class split has no anomalous training or validation images. Its only
real defects are in the test split, which must never influence a choice. To
compare candidate models without the test split, the held-out normal images
(10% of the official training normals, never used for fitting) get synthetic
defects with exactly known masks.

These are a proxy, not a substitute for real validation data. A model that is
better on synthetic defects is not guaranteed to be better on real ones. The
protocol therefore keeps the candidate grid small, selects one setting per method
across all categories, and requires a clear proxy improvement before replacing
a baseline.

Five defect families, loosely mirroring VisA's defect types:
  scratch   thin dark or light polyline                  (scratches, cracks)
  spot      elliptical colour change                     (burnt spots, discolouration)
  texture   Perlin-shaped blob of a procedural texture   (foreign material)
  cutpaste  rotated or flipped patch from another held-out image of the same category
                                                         (misplaced structure)
  missing   blob painted with the background colour      (missing chunks, breakage)

Guarantees, tested in tests/test_synthetic.py:
- each defect is one 8-connected region on the object (its foreground widened by 2 px);
- the mask is exactly the set of changed pixels, so every pixel outside it is
  unchanged;
- areas lie in [MIN_AREA, MAX_AREA] at 256x256;
- generation is deterministic for a given seed;
- only held-out normal images are read.

    python -m src.synthetic --categories pipe_fryum pcb3 --preview <folder>
"""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

from . import config
from .data import load_training_split, read_split

GENERATOR_VERSION = 3  # 2: defects confined to the object; 3: every object of multi-object images (amendment 1)
DEFECT_TYPES = ("scratch", "spot", "texture", "cutpaste", "missing")
PER_IMAGE = 2  # synthetic anomalies per held-out normal image
PROXY_SEED = 0
MIN_AREA, MAX_AREA = 12, 1600  # pixels at 256x256: 0.018% to 2.4% of the image
MIN_CHANGE = 3.0  # a pixel counts as changed if some channel moved by at least this (0-255)
MIN_MEAN_CHANGE = 10.0  # mean absolute change inside the mask, so the defect is visible
MAX_TRIES = 40
MIN_OBJECT_FRACTION = 0.1  # objects smaller than this fraction of the largest are treated as noise
MIN_OBJECT_PX = 50
_EIGHT = np.ones((3, 3), dtype=bool)


# ---------------------------------------------------------------- helpers
def foreground_mask(img: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Object mask and background colour of a uint8 [3, H, W] image whose objects
    sit on a roughly uniform background (all VisA categories). Keeps every object
    at least MIN_OBJECT_FRACTION the size of the largest, so multi-object images
    (candle: 4 objects, capsules: about 15, macaroni: 4) get defects on any of them.
    Falls back to the whole image if no clear object is found."""
    x = img.transpose(1, 2, 0).astype(np.float32)
    b = 4
    border = np.concatenate([x[:b].reshape(-1, 3), x[-b:].reshape(-1, 3),
                             x[:, :b].reshape(-1, 3), x[:, -b:].reshape(-1, 3)])
    bg = np.median(border, axis=0)
    thr = max(25.0, 1.5 * float(np.percentile(np.linalg.norm(border - bg, axis=1), 99)))
    fg = np.linalg.norm(x - bg, axis=2) > thr
    fg = ndimage.binary_opening(fg, iterations=2)
    lab, n = ndimage.label(fg)
    if n == 0:
        return np.ones(fg.shape, bool), bg
    sizes = np.bincount(lab.ravel())[1:]
    keep = np.flatnonzero(sizes >= max(MIN_OBJECT_PX, MIN_OBJECT_FRACTION * sizes.max())) + 1
    fg = ndimage.binary_fill_holes(np.isin(lab, keep))
    if fg.mean() < 0.02:
        return np.ones(fg.shape, bool), bg
    return fg, bg


def perlin(shape: tuple[int, int], res: int, rng: np.random.Generator) -> np.ndarray:
    """2-D Perlin noise in about [-1, 1], with `res` cells per side."""
    h, w = shape
    angles = rng.uniform(0, 2 * np.pi, (res + 1, res + 1))
    grads = np.stack([np.cos(angles), np.sin(angles)], axis=-1)
    yy, xx = np.meshgrid(np.linspace(0, res, h, endpoint=False), np.linspace(0, res, w, endpoint=False),
                         indexing="ij")
    y0, x0 = yy.astype(int), xx.astype(int)
    fy, fx = yy - y0, xx - x0

    def dot(dy, dx):
        g = grads[y0 + dy, x0 + dx]
        return g[..., 0] * (fx - dx) + g[..., 1] * (fy - dy)

    def fade(t):
        return t * t * t * (t * (t * 6 - 15) + 10)

    u, v = fade(fx), fade(fy)
    top = dot(0, 0) * (1 - u) + dot(0, 1) * u
    bottom = dot(1, 0) * (1 - u) + dot(1, 1) * u
    return (top * (1 - v) + bottom * v) * np.sqrt(2)


def _random_colour(rng: np.random.Generator) -> np.ndarray:
    return rng.uniform(0, 255, 3).astype(np.float32)


def _blob(size: int, rng: np.random.Generator) -> np.ndarray:
    """Irregular blob in a size x size window: Perlin noise under a radial falloff."""
    n = perlin((size, size), int(rng.choice([2, 3, 4])), rng)
    yy, xx = np.mgrid[:size, :size]
    r = np.hypot(yy - (size - 1) / 2, xx - (size - 1) / 2) / (size / 2)
    field = 0.5 * (n + 1) * np.clip(1.2 - r, 0, 1)
    return field > rng.uniform(0.25, 0.45)


def _place(window: np.ndarray, centre: tuple[int, int], shape: tuple[int, int]) -> np.ndarray:
    """Put a boolean window onto a full-size canvas centred at `centre` (clipped at borders)."""
    canvas = np.zeros(shape, bool)
    h, w = window.shape
    y0, x0 = centre[0] - h // 2, centre[1] - w // 2
    ys, xs = max(0, y0), max(0, x0)
    ye, xe = min(shape[0], y0 + h), min(shape[1], x0 + w)
    if ye > ys and xe > xs:
        canvas[ys:ye, xs:xe] = window[ys - y0:ye - y0, xs - x0:xe - x0]
    return canvas


# ---------------------------------------------------------------- defect families
# Each takes the float32 HWC image and returns a modified copy (pixels outside the
# intended region may change; the caller keeps only the final connected region).

def _scratch(x, centre, rng, **_):
    h, w = x.shape[:2]
    canvas = Image.new("L", (w, h), 0)
    n_seg = int(rng.integers(1, 4))
    seg = rng.uniform(15, 70) / n_seg
    angle = rng.uniform(0, 2 * np.pi)
    pts = [(float(centre[1]), float(centre[0]))]
    for _ in range(n_seg):
        angle += rng.normal(0, 0.6)
        pts.append((pts[-1][0] + seg * np.cos(angle), pts[-1][1] + seg * np.sin(angle)))
    ImageDraw.Draw(canvas).line(pts, fill=255, width=int(rng.integers(1, 3)))
    line = np.asarray(canvas) > 0
    out = x.copy()
    target = x * rng.uniform(0.15, 0.5) if rng.random() < 0.6 else np.minimum(x + rng.uniform(60, 120), 255)
    alpha = rng.uniform(0.7, 1.0)
    out[line] = (1 - alpha) * x[line] + alpha * target[line]
    return out


def _spot(x, centre, rng, **_):
    h, w = x.shape[:2]
    ry, rx = rng.uniform(2.5, 12, size=2)
    t = rng.uniform(0, np.pi)
    yy, xx = np.mgrid[:h, :w]
    u, v = xx - centre[1], yy - centre[0]
    e = ((u * np.cos(t) + v * np.sin(t)) / rx) ** 2 + ((-u * np.sin(t) + v * np.cos(t)) / ry) ** 2
    alpha = np.sqrt(np.clip(1 - e, 0, 1))[..., None]
    if rng.random() < 0.5:  # darkening or burn
        target = x * rng.uniform(0.3, 0.7) + np.array([25, 12, 0], np.float32) * rng.random()
    else:  # colour shift
        d = rng.normal(0, 1, 3)
        target = np.clip(x + (d / (np.linalg.norm(d) + 1e-9) * rng.uniform(40, 90)).astype(np.float32), 0, 255)
    return x + alpha * (target - x)


def _texture(x, centre, rng, **_):
    size = int(rng.integers(16, 44))
    region = _place(_blob(size, rng), centre, x.shape[:2])
    tex_t = 0.5 * (perlin(x.shape[:2], int(rng.choice([4, 6, 8])), rng) + 1)[..., None]
    c1, c2 = _random_colour(rng), _random_colour(rng)
    tex = c1 + (c2 - c1) * tex_t
    beta = rng.uniform(0.5, 0.9)
    out = x.copy()
    out[region] = (1 - beta) * x[region] + beta * tex[region]
    return out


def _cutpaste(x, centre, rng, pool=None, self_index=None, pool_fg=None, **_):
    h, w = x.shape[:2]
    candidates = [j for j in range(len(pool)) if j != self_index]
    j = int(rng.choice(candidates)) if candidates else self_index
    src = pool[j].transpose(1, 2, 0).astype(np.float32)
    ph, pw = int(rng.integers(8, 37)), int(rng.integers(8, 37))
    fg = pool_fg[j] if pool_fg is not None else np.ones((h, w), bool)
    ys, xs = np.nonzero(fg[: h - ph, : w - pw]) if fg[: h - ph, : w - pw].any() else (np.array([0]), np.array([0]))
    k = int(rng.integers(len(ys)))
    patch = src[ys[k]:ys[k] + ph, xs[k]:xs[k] + pw]
    patch = np.rot90(patch, int(rng.integers(4)))
    if rng.random() < 0.5:
        patch = patch[:, ::-1]
    region = _place(np.ones(patch.shape[:2], bool), centre, (h, w))
    out = x.copy()
    pasted = np.zeros_like(x)
    py, px = centre[0] - patch.shape[0] // 2, centre[1] - patch.shape[1] // 2
    yy, xx = np.nonzero(region)
    pasted[yy, xx] = patch[yy - py, xx - px]
    out[region] = pasted[region]
    return out


def _missing(x, centre, rng, bg=None, **_):
    size = int(rng.integers(10, 37))
    region = _place(_blob(size, rng), centre, x.shape[:2])
    out = x.copy()
    fill = np.asarray(bg, np.float32) + rng.normal(0, 4, (int(region.sum()), 3)).astype(np.float32)
    out[region] = np.clip(fill, 0, 255)
    return out


_GENERATORS = {"scratch": _scratch, "spot": _spot, "texture": _texture, "cutpaste": _cutpaste, "missing": _missing}


def make_defect(img: np.ndarray, kind: str, rng: np.random.Generator, fg: np.ndarray, bg: np.ndarray,
                pool: np.ndarray | None = None, self_index: int | None = None,
                pool_fg: list | None = None) -> tuple[np.ndarray, np.ndarray] | None:
    """One synthetic defect on a uint8 [3, H, W] image. Returns (image, mask) or
    None if no valid defect was found in MAX_TRIES attempts. The mask is exactly
    the single 8-connected region of changed pixels; everything else is unchanged."""
    x = img.transpose(1, 2, 0).astype(np.float32)
    inner = ndimage.binary_erosion(fg, iterations=3)
    ys, xs = np.nonzero(inner if inner.any() else fg)
    allowed = ndimage.binary_dilation(fg, iterations=2)  # defects stay on the object; edge chips allowed
    for _ in range(MAX_TRIES):
        k = int(rng.integers(len(ys)))
        new = _GENERATORS[kind](x, (int(ys[k]), int(xs[k])), rng, pool=pool, self_index=self_index,
                                pool_fg=pool_fg, bg=bg)
        new_u8 = np.clip(np.rint(new), 0, 255).astype(np.uint8)
        changed = (np.abs(new_u8.astype(np.int16) - img.transpose(1, 2, 0).astype(np.int16)) >= MIN_CHANGE).any(2)
        changed &= allowed
        lab, n = ndimage.label(changed, structure=_EIGHT)
        if n == 0:
            continue
        sizes = np.bincount(lab.ravel())[1:]
        mask = lab == (np.argmax(sizes) + 1)
        area = int(mask.sum())
        if not MIN_AREA <= area <= MAX_AREA:
            continue
        out = img.transpose(1, 2, 0).copy()
        out[mask] = new_u8[mask]  # pixels outside the region stay exactly as they were
        if np.abs(out.astype(np.int16) - img.transpose(1, 2, 0).astype(np.int16))[mask].mean() < MIN_MEAN_CHANGE:
            continue
        return out.transpose(2, 0, 1).copy(), mask
    return None


# ---------------------------------------------------------------- proxy sets
def build_proxy_set(heldout: np.ndarray, seed: int = PROXY_SEED, per_image: int = PER_IMAGE,
                    category_index: int = 0) -> dict:
    """Proxy validation set from held-out normal images only: each normal image,
    then `per_image` synthetic anomalies made from it. Defect families are cycled
    so each family is used about equally often."""
    n = len(heldout)
    fgs = [foreground_mask(im) for im in heldout]
    images, masks, labels, kinds, base = [], [], [], [], []
    failures = 0
    for i in range(n):
        images.append(heldout[i])
        masks.append(np.zeros(heldout.shape[2:], bool))
        labels.append(0)
        kinds.append("normal")
        base.append(i)
        for k in range(per_image):
            result = None
            for shift in range(len(DEFECT_TYPES)):  # if a family cannot fit, use the next one
                kind = DEFECT_TYPES[(i * per_image + k + category_index + shift) % len(DEFECT_TYPES)]
                rng = np.random.default_rng([seed, category_index, i, k, shift])
                result = make_defect(heldout[i], kind, rng, fgs[i][0], fgs[i][1], pool=heldout,
                                     self_index=i, pool_fg=[f for f, _ in fgs])
                if result is not None:
                    break
                failures += 1
            if result is None:
                raise RuntimeError(f"no valid synthetic defect for held-out image {i}")
            images.append(result[0])
            masks.append(result[1])
            labels.append(1)
            kinds.append(kind)
            base.append(i)
    return {"images": np.stack(images), "masks": np.stack(masks), "labels": np.array(labels, np.int64),
            "kinds": kinds, "base_index": np.array(base, np.int64), "family_fallbacks": failures,
            "foreground_fraction": [float(f.mean()) for f, _ in fgs]}


def load_heldout_images(category: str) -> tuple[np.ndarray, list[str]]:
    """Held-out normal images of a category, from the training-only cache (test
    images are not even decoded there): the same selection as data.load_category's `val`."""
    records = read_split(config.DATA_ROOT, config.SPLIT_CSV, [category])
    d = load_training_split(config.DATA_ROOT, records, category, config.IMAGE_SIZE, config.CACHE_DIR,
                            config.VAL_FRACTION, config.SEED)
    return d["heldout"], d["heldout_paths"]


def proxy_path(category: str) -> Path:
    return Path(config.CACHE_DIR) / f"proxy_{config.IMAGE_SIZE}" / category


def ensure_proxy(category: str, log=print) -> Path:
    """Build (once) and cache the proxy validation set of a category."""
    heldout, paths = load_heldout_images(category)
    out = proxy_path(category)
    fingerprint = {"generator_version": GENERATOR_VERSION, "seed": PROXY_SEED, "per_image": PER_IMAGE,
                   "size": config.IMAGE_SIZE, "category": category, "heldout_paths": paths,
                   "defect_types": list(DEFECT_TYPES), "min_area": MIN_AREA, "max_area": MAX_AREA}
    meta_file = out / "meta.json"
    if meta_file.exists() and (out / "images.npy").exists() and (out / "masks.npy").exists():
        meta = json.loads(meta_file.read_text(encoding="utf-8"))
        if meta.get("fingerprint") == fingerprint:
            return out
    out.mkdir(parents=True, exist_ok=True)
    log(f"[proxy] building {category}: {len(heldout)} held-out normals x {PER_IMAGE} synthetic defects")
    proxy = build_proxy_set(heldout, PROXY_SEED, PER_IMAGE, config.CATEGORIES.index(category))
    for name, arr in (("images", proxy["images"]), ("masks", proxy["masks"].astype(np.uint8))):
        tmp = out / f"{name}.tmp.npy"
        np.save(tmp, arr)
        os.replace(tmp, out / f"{name}.npy")
    areas = proxy["masks"].reshape(len(proxy["masks"]), -1).sum(1)[proxy["labels"] == 1]
    meta = {"fingerprint": fingerprint, "labels": proxy["labels"].tolist(), "kinds": proxy["kinds"],
            "base_index": proxy["base_index"].tolist(), "family_fallbacks": proxy["family_fallbacks"],
            "foreground_fraction": proxy["foreground_fraction"],
            "area_px": {"min": int(areas.min()), "median": float(np.median(areas)), "max": int(areas.max())},
            "note": "Synthetic defects on held-out normal images: a validation proxy, not real validation data."}
    tmp = out / "meta.tmp.json"
    tmp.write_text(json.dumps(meta), encoding="utf-8")
    os.replace(tmp, meta_file)
    return out


def load_proxy(category: str) -> dict:
    out = proxy_path(category)
    meta = json.loads((out / "meta.json").read_text(encoding="utf-8"))
    return {"images": np.load(out / "images.npy", mmap_mode="r"), "masks": np.load(out / "masks.npy").astype(bool),
            "labels": np.array(meta["labels"], np.int64), "kinds": meta["kinds"], "meta": meta}


def preview(category: str, folder: Path, n_per_kind: int = 4) -> Path:
    """Figure with examples of each defect family (outlined), for visual checking."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    p = load_proxy(category)
    fig, axes = plt.subplots(len(DEFECT_TYPES), n_per_kind * 2, figsize=(2 * n_per_kind * 2, 2.1 * len(DEFECT_TYPES)))
    for r, kind in enumerate(DEFECT_TYPES):
        idx = [i for i, k in enumerate(p["kinds"]) if k == kind][:n_per_kind]
        for c, i in enumerate(idx):
            img = np.asarray(p["images"][i]).transpose(1, 2, 0)
            m = p["masks"][i]
            ys, xs = np.nonzero(m)
            cy, cx = int(ys.mean()), int(xs.mean())
            y0, x0 = np.clip(cy - 32, 0, 192), np.clip(cx - 32, 0, 192)
            axes[r, 2 * c].imshow(img)
            axes[r, 2 * c].contour(m, levels=[0.5], colors="red", linewidths=0.6)
            axes[r, 2 * c + 1].imshow(img[y0:y0 + 64, x0:x0 + 64], interpolation="nearest")
            axes[r, 2 * c + 1].contour(m[y0:y0 + 64, x0:x0 + 64], levels=[0.5], colors="red", linewidths=0.6)
            axes[r, 2 * c].set_title(f"{kind}, {int(m.sum())} px", fontsize=7)
    for ax in axes.ravel():
        ax.set_xticks([])
        ax.set_yticks([])
    fig.suptitle(f"{category}: synthetic defects on held-out normal images (validation proxy); "
                 "red = mask; right of each pair = 64x64 zoom", fontsize=9)
    fig.tight_layout()
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / f"proxy_preview_{category}.png"
    fig.savefig(path, dpi=100)
    plt.close(fig)
    return path


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Build proxy validation sets from held-out normal images.")
    ap.add_argument("--categories", nargs="+", required=True, choices=config.CATEGORIES)
    ap.add_argument("--preview", type=Path, help="folder for preview figures")
    a = ap.parse_args()
    for c in a.categories:
        ensure_proxy(c)
        meta = load_proxy(c)["meta"]
        print(f"{c}: {sum(meta['labels'])} synthetic anomalies, {len(meta['labels']) - sum(meta['labels'])} normals, "
              f"areas {meta['area_px']}, family fallbacks {meta['family_fallbacks']}")
        if a.preview:
            print("preview:", preview(c, a.preview))
