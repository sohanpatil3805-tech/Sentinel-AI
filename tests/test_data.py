from collections import Counter

import numpy as np
import pytest
from PIL import Image

from src.config import DATA_ROOT, SPLIT_CSV
from src.data import CATEGORIES, load_image, load_mask, read_annotations, read_split, split_train_val

needs_visa = pytest.mark.skipif(not (DATA_ROOT / SPLIT_CSV).exists(), reason="VisA not found")


@pytest.fixture(scope="module")
def records():
    return read_split(DATA_ROOT, SPLIT_CSV)


@needs_visa
def test_official_split_counts(records):
    assert len(records) == 10821
    assert {r.category for r in records} == set(CATEGORIES)
    c = Counter((r.category, r.split, r.label) for r in records)
    assert (c["pipe_fryum", "train", 0], c["pipe_fryum", "test", 0], c["pipe_fryum", "test", 1]) == (450, 50, 100)
    assert (c["pcb3", "train", 0], c["pcb3", "test", 0], c["pcb3", "test", 1]) == (905, 101, 100)
    assert sum(n for (_, split, label), n in c.items() if split == "train" and label) == 0
    assert sum(n for (_, split, label), n in c.items() if split == "test" and label) == 1200


@needs_visa
def test_paths_masks_and_defects_are_consistent(records):
    assert len({r.image for r in records}) == len(records)
    for r in records:
        assert (DATA_ROOT / r.image).is_file()
        assert bool(r.mask) == bool(r.label)
        assert (r.defect == "normal") == (r.label == 0)
        if r.mask:
            assert (DATA_ROOT / r.mask).is_file()


@needs_visa
def test_annotations_cover_split(records):
    anno = read_annotations(DATA_ROOT, "pcb3")
    pcb3 = [r for r in records if r.category == "pcb3"]
    assert {r.image for r in pcb3} == set(anno)


def test_validation_split_is_deterministic_and_disjoint():
    fit, val = split_train_val(450, 0.1, seed=0)
    assert len(val) == 45 and len(fit) == 405
    assert not set(fit) & set(val)
    assert set(fit) | set(val) == set(range(450))
    fit2, val2 = split_train_val(450, 0.1, seed=0)
    assert np.array_equal(val, val2) and np.array_equal(fit, fit2)
    _, val3 = split_train_val(450, 0.1, seed=1)
    assert not np.array_equal(val, val3)


def test_mask_instance_ids_are_binarized(tmp_path):
    a = np.zeros((40, 60), np.uint8)
    a[5:10, 5:10] = 1  # instance ids, not 255
    a[20:30, 40:50] = 8
    Image.fromarray(a).save(tmp_path / "m.png")
    m = load_mask(tmp_path / "m.png", 20)
    assert m.dtype == bool and m.shape == (20, 20)
    assert m.any() and m.sum() < m.size
    full = load_mask(tmp_path / "m.png", 40)  # same height: only width is scaled
    assert full[7, 5] and full[25, 30] and not full[0, 0]


def test_image_resize_shape(tmp_path):
    rgb = (np.random.default_rng(0).random((100, 150, 3)) * 255).astype(np.uint8)
    Image.fromarray(rgb).save(tmp_path / "x.png")
    x = load_image(tmp_path / "x.png", 32)
    assert x.shape == (3, 32, 32) and x.dtype == np.uint8


@needs_visa
def test_real_masks_have_ids_and_survive_resize(records):
    anomalies = [r for r in records if r.category == "pipe_fryum" and r.label][:5]
    for r in anomalies:
        raw = np.asarray(Image.open(DATA_ROOT / r.mask))
        assert raw.max() < 255  # instance ids: thresholding at 128 would lose them
        assert load_mask(DATA_ROOT / r.mask, 256).any()
