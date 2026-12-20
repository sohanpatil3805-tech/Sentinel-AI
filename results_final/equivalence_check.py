"""Stage-4 equivalence check (amendment 4), run BEFORE any test metric is read.
Compares each category's held-out normal image scores from stage 4 (predictions.npz:
val_scores_default, batch 8) with the label-0 scores of the stage-3 proxy_scores.npz
(batch 1): same held-out images, same frozen model. Reads no test array."""
import json, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, ".")
from src import config
TOL = 1e-4
rows, ok_all = [], True
for c in config.CATEGORIES:
    with np.load(f"results_final/patchcore_r18/{c}/predictions.npz") as z:
        v = z["val_scores_default"].astype(np.float64)        # only the held-out key is touched
    with np.load(f"results_validation/patchcore_r18/p3_r0.1/{c}/proxy_scores.npz") as z:
        p = z["scores_default"][z["labels"] == 0].astype(np.float64)
    same_n = len(v) == len(p)
    d_ordered = float(np.max(np.abs(v - p))) if same_n else float("nan")
    d_sorted = float(np.max(np.abs(np.sort(v) - np.sort(p)))) if same_n else float("nan")
    rel = float(np.max(np.abs(v - p) / np.maximum(np.abs(p), 1e-12))) if same_n else float("nan")
    ok = same_n and d_ordered <= TOL
    ok_all &= ok
    rows.append({"category": c, "n_heldout_stage4": len(v), "n_heldout_stage3": len(p), "max_abs_diff_ordered": d_ordered,
                 "max_abs_diff_sorted": d_sorted, "max_rel_diff": rel, "pass": bool(ok)})
    print(f"{c:11} n={len(v):3}/{len(p):3} max|diff| ordered {d_ordered:.2e} sorted {d_sorted:.2e} rel {rel:.2e} {'PASS' if ok else 'FAIL'}")
out = {"tolerance": TOL, "all_pass": bool(ok_all), "rows": rows,
       "note": "held-out normal scores only; no test score, label or metric was read"}
Path("results_final/equivalence_check.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
print("ALL PASS" if ok_all else "NOT ALL PASS -> record deviation")
