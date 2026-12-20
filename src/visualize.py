"""Qualitative figure per category: the first anomalous and normal test images
in split order (not hand-picked), their ground truth, and each method's map.

Each map is scaled with that method's held-out normal statistics only:
blue = the median normal level, red = at or above the pixel threshold.
"""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

from . import config  # noqa: E402
from .data import cache_path  # noqa: E402

LABELS = {"padim": "PaDiM R18", "patchcore_r18": "PatchCore R18",
          "patchcore_wrn50": "PatchCore WRN50", "cae": "CAE (SSIM)"}


def category_figure(results_dir: Path, category: str, methods=tuple(LABELS)) -> Path | None:
    results_dir = Path(results_dir)
    done = [m for m in methods if (results_dir / m / category / "metrics.json").exists()]
    if not done:
        return None
    cache = cache_path(config.CACHE_DIR, category, config.IMAGE_SIZE)
    meta = json.loads((cache / "meta.json").read_text(encoding="utf-8"))
    all_images = np.load(cache / "images.npy", mmap_mode="r")
    test_rows = [i for i, r in enumerate(meta["records"]) if r["split"] == "test"]
    masks = np.load(cache / "masks.npy")

    first = np.load(results_dir / done[0] / category / "predictions.npz")
    labels, defects = first["test_labels"], first["test_defects"]
    idx = np.concatenate([np.flatnonzero(labels == 1)[:4], np.flatnonzero(labels == 0)[:1]])
    has_recon = "cae" in done
    ncols = 2 + len(done) + int(has_recon)
    fig, axes = plt.subplots(len(idx), ncols, figsize=(2.1 * ncols, 2.2 * len(idx)), squeeze=False)

    info = {}
    for m in done:
        rec = json.loads((results_dir / m / category / "metrics.json").read_text(encoding="utf-8"))
        v = rec["primary_variant"]
        pred = np.load(results_dir / m / category / "predictions.npz")
        info[m] = (np.load(results_dir / m / category / f"maps_{v}.npy", mmap_mode="r"),
                   pred[f"test_scores_{v}"], rec["thresholds"][v], pred)

    for row, i in enumerate(idx):
        image = all_images[test_rows[i]].transpose(1, 2, 0)
        cells = [("image", image, None), ("ground truth", image, masks[i])]
        for c, (title, img, mask) in enumerate(cells):
            ax = axes[row, c]
            ax.imshow(img)
            if mask is not None and mask.any():
                ax.contour(mask, levels=[0.5], colors="lime", linewidths=0.8)
            if row == 0:
                ax.set_title(title, fontsize=8)
        axes[row, 0].set_ylabel(str(defects[i])[:28], fontsize=7)
        for c, m in enumerate(done, start=2):
            maps, scores, thr, _ = info[m]
            lo, hi = thr["val_map_median"], thr["pixel"]
            ax = axes[row, c]
            ax.imshow(image)
            ax.imshow(np.clip((maps[i].astype(np.float32) - lo) / max(hi - lo, 1e-12), 0, 1),
                      cmap="jet", alpha=0.5, vmin=0, vmax=1)
            if masks[i].any():
                ax.contour(masks[i], levels=[0.5], colors="white", linewidths=0.6)
            flagged = "flagged" if scores[i] > thr["image"] else "not flagged"
            ax.set_xlabel(f"{flagged} ({scores[i]:.3g})", fontsize=6)
            if row == 0:
                ax.set_title(LABELS.get(m, m), fontsize=8)
        if has_recon:
            pred = info["cae"][3]
            k = int(np.flatnonzero(pred["recon_index"] == i)[0])
            ax = axes[row, -1]
            ax.imshow(pred["recon"][k].transpose(1, 2, 0))
            if row == 0:
                ax.set_title("CAE reconstruction", fontsize=8)
    for ax in axes.ravel():
        ax.set_xticks([])
        ax.set_yticks([])
    fig.suptitle(f"{category}: first {len(idx) - 1} anomalous and 1 normal test image "
                 "(white/green outline = ground truth)", fontsize=9)
    fig.tight_layout()
    out = results_dir / "figures" / f"{category}.png"
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, dpi=110)
    plt.close(fig)
    return out
