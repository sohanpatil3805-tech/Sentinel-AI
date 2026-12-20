"""Stage-2 check of src/bootstrap.py at real scale, on permitted non-test data only:
the pcb3 proxy validation set (held-out normals + synthetic defects) with two
CONTROLLED score maps built from the known masks (no model, no test data).

    set OPENBLAS_NUM_THREADS=1
    python protocol/stage2_checks/bootstrap_scale_check.py D:/Industrial-Anomaly-Detection pcb3
"""
import sys
import time

import numpy as np
from scipy.ndimage import gaussian_filter

sys.path.insert(0, sys.argv[1])
from src import config  # noqa: E402
from src.bootstrap import (N_BOOT, bootstrap_job, category_seed, interval_table, paired_difference,  # noqa: E402
                           resample_indices)
from src.metrics import quantile_threshold  # noqa: E402
from src.monitor import MB, process_memory, system_memory  # noqa: E402
from src.synthetic import load_proxy  # noqa: E402

category = sys.argv[2]
p = load_proxy(category)
masks, labels = p["masks"], p["labels"]
rng = np.random.default_rng(0)
blur = lambda s: np.stack([gaussian_filter(m.astype(np.float32), s) for m in masks])  # noqa: E731
maps = {"sharp": blur(2.0) * 1.0 + rng.normal(0, 0.08, masks.shape).astype(np.float32),
        "weak": blur(4.0) * 0.5 + rng.normal(0, 0.08, masks.shape).astype(np.float32)}
print(f"{category} proxy: {len(labels)} images ({labels.sum()} synthetic anomalies), {masks.size / 1e6:.1f} M pixels; "
      f"free commit {system_memory()['commit_available'] / MB:.0f} MB")

idx = resample_indices(labels, N_BOOT, category_seed(config.CATEGORIES.index(category)))
res = {}
for name, m in maps.items():
    scores = m.reshape(len(m), -1).max(1)
    normal = labels == 0
    # A threshold for this check only: 99th percentile of the normals' scores and map maxima.
    thr_img, thr_pix = quantile_threshold(scores[normal], 0.99), quantile_threshold(scores[normal], 0.99)
    t0 = time.perf_counter()
    res[name] = bootstrap_job(scores, labels, m, masks, thr_img, thr_pix, idx)
    b = res[name]["binning"]
    print(f"\n[{name}] bootstrap B={N_BOOT} in {time.perf_counter() - t0:.1f}s; binning check over {b['checked_rows']} rows "
          f"({b['n_edges']} edges, {b['n_bins_per_class']} bins/class): max |diff| {b['max_abs_diff']:.1e} "
          f"{ {k: f'{v:.1e}' for k, v in b['diffs'].items()} } ok={b['ok']}")
    for k, row in interval_table(res[name]["point"], res[name]["samples"]).items():
        print(f"  {k:14} {row['value']:.4f}  95% CI [{row['ci'][0]:.4f}, {row['ci'][1]:.4f}]  boot sd {row['boot_std']:.4f}")

print("\nPaired differences on the same resamples:")
for k in ("img_auroc", "pix_ap", "aupro"):
    d = paired_difference(res["sharp"]["samples"][k], res["weak"]["samples"][k])
    z = paired_difference(res["sharp"]["samples"][k], res["sharp"]["samples"][k])
    print(f"  {k:10} sharp - weak: {d['mean_diff']:+.4f} CI [{d['ci'][0]:+.4f}, {d['ci'][1]:+.4f}] excludes 0: {d['excludes_zero']}"
          f" | sharp - sharp: {z['mean_diff']:+.1e} CI [{z['ci'][0]:+.1e}, {z['ci'][1]:+.1e}]")
pm = process_memory()
print(f"\nprocess peak RAM {pm['peak_rss'] / MB:.0f} MB, peak commit {pm['peak_private'] / MB:.0f} MB")
