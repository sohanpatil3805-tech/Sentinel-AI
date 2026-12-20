"""VisA one-class split: reading the CSVs, the held-out validation subset, and a
decoded uint8 cache so JPEGs are decoded once rather than once per method.

There is no DataLoader and so no worker processes: batches are slices of
in-memory arrays. This module does not import torch, so the experiment driver
can build caches without starting CUDA.
"""
from __future__ import annotations

import csv
import json
import os
from concurrent.futures import ThreadPoolExecutor
from dataclasses import asdict, dataclass, field
from pathlib import Path

import numpy as np
from PIL import Image

from .config import CATEGORIES  # noqa: F401  (re-exported)

CACHE_VERSION = 1  # bump when preprocessing changes, to rebuild caches


@dataclass(frozen=True)
class Record:
    category: str
    split: str  # "train" or "test"
    label: int  # 0 normal, 1 anomaly
    image: str  # relative to the data root, forward slashes
    mask: str  # "" for normal images
    defect: str  # description from image_anno.csv, "normal" for normal images


def read_annotations(root: Path | str, category: str) -> dict[str, str]:
    """image path -> label text from <category>/image_anno.csv."""
    with open(Path(root) / category / "image_anno.csv", newline="", encoding="utf-8-sig") as f:
        return {row["image"]: row["label"] for row in csv.DictReader(f)}


def read_split(root: Path | str, split_csv: str = "split_csv/1cls.csv",
               categories: list[str] | tuple[str, ...] | None = None) -> list[Record]:
    """Rows of the split CSV, validated, in file order."""
    root = Path(root)
    with open(root / split_csv, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames != ["object", "split", "label", "image", "mask"]:
            raise ValueError(f"unexpected columns in {split_csv}: {reader.fieldnames}")
        rows = list(reader)
    wanted = set(categories) if categories is not None else {r["object"] for r in rows}
    unknown = wanted - {r["object"] for r in rows}
    if unknown:
        raise ValueError(f"categories not in {split_csv}: {sorted(unknown)}")

    defects: dict[str, str] = {}
    for c in sorted(wanted):
        defects.update(read_annotations(root, c))

    records = []
    for r in rows:
        if r["object"] not in wanted:
            continue
        if r["split"] not in ("train", "test") or r["label"] not in ("normal", "anomaly"):
            raise ValueError(f"bad row: {r}")
        label = int(r["label"] == "anomaly")
        if bool(label) != bool(r["mask"]):
            raise ValueError(f"anomalies need a mask and normal images must not have one: {r}")
        if r["split"] == "train" and label:
            raise ValueError(f"anomaly in the one-class training split: {r}")
        if not r["image"].startswith(r["object"] + "/"):
            raise ValueError(f"image outside its category folder: {r}")
        records.append(Record(r["object"], r["split"], label, r["image"], r["mask"],
                              defects.get(r["image"], "")))
    return records


def split_train_val(n_train: int, val_fraction: float, seed: int) -> tuple[np.ndarray, np.ndarray]:
    """Deterministic partition of range(n_train) into (fit, validation) indices."""
    n_val = int(round(n_train * val_fraction))
    if not 0 < n_val < n_train:
        raise ValueError(f"validation size {n_val} invalid for {n_train} training images")
    perm = np.random.default_rng(seed).permutation(n_train)
    return np.sort(perm[n_val:]), np.sort(perm[:n_val])


def load_image(path: Path | str, size: int) -> np.ndarray:
    """RGB uint8 array [3, size, size]. Pillow's bilinear resize low-pass filters
    when shrinking, so downscaling from ~1500x1000 does not alias."""
    with Image.open(path) as im:
        im = im.convert("RGB").resize((size, size), Image.Resampling.BILINEAR)
        return np.asarray(im, dtype=np.uint8).transpose(2, 0, 1).copy()


def load_mask(path: Path | str, size: int) -> np.ndarray:
    """Boolean defect mask [size, size].

    VisA masks store defect-instance ids (0..8), not 0/255, so any nonzero value
    is a defect. Nearest-neighbour resizing keeps the mask binary.
    """
    with Image.open(path) as m:
        a = np.asarray(m)
    if a.ndim == 3:
        a = a.any(axis=2)
    binary = Image.fromarray(((a > 0) * 255).astype(np.uint8))
    return np.asarray(binary.resize((size, size), Image.Resampling.NEAREST)) > 127


def _category_records(records: list[Record], category: str) -> list[Record]:
    recs = [r for r in records if r.category == category]
    if not recs:
        raise ValueError(f"no records for {category}")
    return recs


def cache_path(cache_dir: Path | str, category: str, size: int) -> Path:
    return Path(cache_dir) / f"visa_{size}" / category


def ensure_cache(root: Path | str, records: list[Record], category: str, size: int,
                 cache_dir: Path | str, threads: int = 4, log=print) -> Path:
    """Decode and resize every image of a category once into images.npy (uint8)
    and masks.npy (test masks). Rebuilt when the records or preprocessing change.

    Decoding uses a few threads in this process (Pillow releases the GIL while
    decoding); no extra processes are started.
    """
    root = Path(root)
    out = cache_path(cache_dir, category, size)
    recs = _category_records(records, category)
    fingerprint = {"version": CACHE_VERSION, "size": size, "records": [asdict(r) for r in recs]}
    meta_file = out / "meta.json"
    if meta_file.exists() and (out / "images.npy").exists() and (out / "masks.npy").exists():
        with open(meta_file, encoding="utf-8") as f:
            if json.load(f) == fingerprint:
                return out

    out.mkdir(parents=True, exist_ok=True)
    log(f"[cache] decoding {len(recs)} images of {category} to {size}x{size}")
    tmp_images = out / "images.tmp.npy"
    images = np.lib.format.open_memmap(tmp_images, mode="w+", dtype=np.uint8,
                                       shape=(len(recs), 3, size, size))
    with ThreadPoolExecutor(max_workers=threads) as pool:
        for i, arr in enumerate(pool.map(lambda r: load_image(root / r.image, size), recs)):
            images[i] = arr
    images.flush()
    del images

    test = [r for r in recs if r.split == "test"]
    masks = np.zeros((len(test), size, size), dtype=np.uint8)
    for j, r in enumerate(test):
        if r.label:
            m = load_mask(root / r.mask, size)
            if not m.any():
                raise RuntimeError(f"defect disappears when the mask is resized: {r.mask}")
            masks[j] = m
    tmp_masks = out / "masks.tmp.npy"
    np.save(tmp_masks, masks)

    os.replace(tmp_images, out / "images.npy")
    os.replace(tmp_masks, out / "masks.npy")
    tmp_meta = out / "meta.tmp.json"
    with open(tmp_meta, "w", encoding="utf-8") as f:
        json.dump(fingerprint, f)
    os.replace(tmp_meta, meta_file)  # written last: its presence marks a finished cache
    return out


@dataclass
class CategoryData:
    category: str
    train: np.ndarray  # uint8 [N, 3, S, S], official training normals minus the validation subset
    val: np.ndarray  # uint8, held-out official training normals
    test: np.ndarray  # uint8, official test images
    test_labels: np.ndarray  # int64 [N_test], 1 = anomaly
    test_masks: np.ndarray  # bool [N_test, S, S]
    train_paths: list[str] = field(default_factory=list)
    val_paths: list[str] = field(default_factory=list)
    test_paths: list[str] = field(default_factory=list)
    test_defects: list[str] = field(default_factory=list)


def load_category(root: Path | str, records: list[Record], category: str, size: int,
                  cache_dir: Path | str, val_fraction: float, seed: int, log=print) -> CategoryData:
    out = ensure_cache(root, records, category, size, cache_dir, log=log)
    recs = _category_records(records, category)
    images = np.load(out / "images.npy", mmap_mode="r")
    masks = np.load(out / "masks.npy").astype(bool)
    if images.shape[0] != len(recs) or masks.shape[0] != sum(r.split == "test" for r in recs):
        raise RuntimeError(f"cache for {category} does not match the split; delete {out}")

    train_idx = np.array([i for i, r in enumerate(recs) if r.split == "train"])
    test_idx = np.array([i for i, r in enumerate(recs) if r.split == "test"])
    fit_sel, val_sel = split_train_val(len(train_idx), val_fraction, seed)
    fit_idx, val_idx = train_idx[fit_sel], train_idx[val_sel]

    data = CategoryData(
        category=category,
        train=np.ascontiguousarray(images[fit_idx]),
        val=np.ascontiguousarray(images[val_idx]),
        test=np.ascontiguousarray(images[test_idx]),
        test_labels=np.array([recs[i].label for i in test_idx], dtype=np.int64),
        test_masks=masks,
        train_paths=[recs[i].image for i in fit_idx],
        val_paths=[recs[i].image for i in val_idx],
        test_paths=[recs[i].image for i in test_idx],
        test_defects=[recs[i].defect for i in test_idx],
    )
    del images
    if set(data.train_paths) & set(data.val_paths) or set(data.train_paths + data.val_paths) & set(data.test_paths):
        raise RuntimeError(f"train/val/test overlap in {category}")
    if (data.test_masks.reshape(len(test_idx), -1).any(1) != data.test_labels.astype(bool)).any():
        raise RuntimeError(f"mask presence disagrees with labels in {category}")
    return data


# ---------------------------------------------------------------- stage 3: training images only
TRAINING_CACHE_SUBDIR = "train_only"


def training_cache_dir(cache_dir: Path | str) -> Path:
    return Path(cache_dir) / TRAINING_CACHE_SUBDIR


def ensure_training_cache(root: Path | str, records: list[Record], category: str, size: int,
                          cache_dir: Path | str, threads: int = 4, log=print) -> Path:
    """uint8 cache of a category's official TRAINING images only (fit + held-out),
    for proxy validation. Test images are not decoded, so nothing in stage 3 can
    read them. Same decoding as ensure_cache, so pixels are identical."""
    train = [r for r in _category_records(records, category) if r.split == "train"]
    if any(r.label for r in train):
        raise RuntimeError(f"anomaly among the training records of {category}")
    return ensure_cache(root, train, category, size, training_cache_dir(cache_dir), threads, log)


def load_training_split(root: Path | str, records: list[Record], category: str, size: int,
                        cache_dir: Path | str, val_fraction: float, seed: int, log=print) -> dict:
    """Fit and held-out images of a category from the training-only cache: the same
    selection as load_category's `train` and `val` (same split function and order)."""
    out = ensure_training_cache(root, records, category, size, cache_dir, log=log)
    meta = json.loads((out / "meta.json").read_text(encoding="utf-8"))
    recs = meta["records"]
    if any(r["split"] != "train" for r in recs):
        raise RuntimeError(f"training-only cache of {category} contains non-training records")
    images = np.load(out / "images.npy", mmap_mode="r")
    fit_sel, val_sel = split_train_val(len(recs), val_fraction, seed)
    return {"fit": np.ascontiguousarray(images[fit_sel]), "heldout": np.ascontiguousarray(images[val_sel]),
            "fit_paths": [recs[i]["image"] for i in fit_sel], "heldout_paths": [recs[i]["image"] for i in val_sel]}
