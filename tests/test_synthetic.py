import numpy as np
import pytest
from scipy import ndimage

from src import config
from src.data import read_split, split_train_val
from src.synthetic import (DEFECT_TYPES, MAX_AREA, MIN_AREA, MIN_MEAN_CHANGE, build_proxy_set, foreground_mask,
                           make_defect)


def _object_images(n=6, size=256, seed=0):
    """Controlled 'normal' images: a textured ellipse (the object) on a dark background."""
    rng = np.random.default_rng(seed)
    yy, xx = np.mgrid[:size, :size]
    obj = ((yy - 128) / 70.0) ** 2 + ((xx - 128) / 95.0) ** 2 <= 1
    imgs = []
    for _ in range(n):
        img = np.full((size, size, 3), 15, np.float32) + rng.normal(0, 2, (size, size, 3))
        tex = 150 + 30 * np.sin(xx / 7.0)[..., None] + rng.normal(0, 6, (size, size, 3))
        img[obj] = tex[obj] * np.array([1.0, 0.85, 0.6])
        imgs.append(np.clip(img, 0, 255).astype(np.uint8).transpose(2, 0, 1))
    return np.stack(imgs), obj


def test_foreground_keeps_every_object_of_a_multi_object_image():
    """Generator v3: images like candle (4 objects) or capsules get defects on any object."""
    size = 256
    yy, xx = np.mgrid[:size, :size]
    img = np.full((size, size, 3), 12, np.uint8)
    centres = [(64, 64), (64, 192), (192, 64), (192, 192)]
    for i, (cy, cx) in enumerate(centres):
        r = 30 if i else 40  # one larger object; the others are 56% of its area
        img[(yy - cy) ** 2 + (xx - cx) ** 2 <= r * r] = (180, 150, 90)
    img[5:8, 5:8] = 200  # speck: far below 10% of the largest object, treated as noise
    fg, _ = foreground_mask(img.transpose(2, 0, 1))
    assert all(fg[cy, cx] for cy, cx in centres) and not fg[6, 6]


def test_foreground_mask_finds_the_object():
    imgs, obj = _object_images()
    fg, bg = foreground_mask(imgs[0])
    iou = (fg & obj).sum() / (fg | obj).sum()
    assert iou > 0.95 and np.all(bg < 30)


@pytest.mark.parametrize("kind", DEFECT_TYPES)
def test_each_defect_is_one_visible_region_and_changes_nothing_else(kind):
    imgs, obj = _object_images()
    fg, bg = foreground_mask(imgs[0])
    pool_fg = [foreground_mask(im)[0] for im in imgs]
    for s in range(15):
        res = make_defect(imgs[0], kind, np.random.default_rng(s), fg, bg, pool=imgs, self_index=0, pool_fg=pool_fg)
        assert res is not None
        out, mask = res
        assert out.dtype == np.uint8 and out.shape == imgs[0].shape
        assert MIN_AREA <= mask.sum() <= MAX_AREA
        assert ndimage.label(mask, structure=np.ones((3, 3)))[1] == 1  # one 8-connected region
        assert np.array_equal(out[:, ~mask], imgs[0][:, ~mask])  # nothing outside the mask changed
        change = np.abs(out.astype(int) - imgs[0].astype(int))
        assert change.max(0)[mask].min() >= 3  # every mask pixel really changed
        assert change[:, mask].mean() >= MIN_MEAN_CHANGE
        assert not (mask & ~ndimage.binary_dilation(fg, iterations=2)).any()  # entirely on the object


def test_proxy_set_is_deterministic_balanced_and_keeps_normals():
    imgs, _ = _object_images()
    a = build_proxy_set(imgs, seed=0, per_image=2)
    b = build_proxy_set(imgs, seed=0, per_image=2)
    c = build_proxy_set(imgs, seed=1, per_image=2)
    assert np.array_equal(a["images"], b["images"]) and np.array_equal(a["masks"], b["masks"])
    assert not np.array_equal(a["images"], c["images"])
    assert a["labels"].tolist() == [0, 1, 1] * len(imgs)
    normals = a["labels"] == 0
    assert np.array_equal(a["images"][normals], imgs) and not a["masks"][normals].any()
    assert all(a["masks"][i].any() for i in np.flatnonzero(~normals))
    kinds = [k for k, lab in zip(a["kinds"], a["labels"]) if lab]
    counts = [kinds.count(k) for k in DEFECT_TYPES]
    assert sum(counts) == 12 and max(counts) - min(counts) <= 1 + a["family_fallbacks"]


@pytest.mark.skipif(not (config.DATA_ROOT / config.SPLIT_CSV).exists(), reason="VisA not found")
def test_heldout_loader_reads_only_heldout_training_normals():
    from src.synthetic import load_heldout_images
    imgs, paths = load_heldout_images("pipe_fryum")
    # Expected held-out paths, derived from the split CSV independently of the cache.
    recs = read_split(config.DATA_ROOT, config.SPLIT_CSV, ["pipe_fryum"])
    train = [r for r in recs if r.split == "train"]
    _, val_sel = split_train_val(len(train), config.VAL_FRACTION, config.SEED)
    assert paths == [train[i].image for i in val_sel]
    test_paths = {r.image for r in recs if r.split == "test"}
    assert not set(paths) & test_paths and all(r.label == 0 for r in train)
    assert imgs.shape == (len(paths), 3, config.IMAGE_SIZE, config.IMAGE_SIZE) and imgs.dtype == np.uint8
