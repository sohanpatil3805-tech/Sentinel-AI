# Final report: PatchCore (ResNet18) on VisA, official 1-class test evaluation

**Scope (decision D-01, binding by amendment 4).** This report evaluates **one** method: PatchCore with a frozen ImageNet ResNet18 backbone, configured as follows:
- layers 2+3 with 3×3 neighbourhood pooling;
- a 10% greedy coreset;
- the maximum patch nearest-neighbour image score (`p3_r0.1_nn`);
- 256×256 input.

It makes **no claim** that PatchCore is better or worse than any other method; published results appear only as context (§7).

**Result labels.** Every number in §3–§6 is an **OFFICIAL TEST** result: one evaluation (stage 4) plus its analysis (stage 5). The pre-protocol trial results and the stage-3 synthetic-proxy results are separate result sets and are not mixed into any table here.

## 1. Summary

- **Detection (image AUROC):** 0.918 [95% CI 0.906, 0.929] as the mean over the 12 categories, and 0.908 [0.895, 0.922] over the 10 categories whose test sets were never seen before stage 4.
- **Localisation (AUPRO up to FPR 0.3, at 256 px):** 0.881 [0.870, 0.893] for the 12 categories, and 0.877 [0.864, 0.889] for the 10.
- **Robustness:** both primary results meet the protocol's robustness rule, so the 12- and 10-category results agree.
- **Other metrics:**
  - pixel AUROC 0.985 [0.982, 0.986];
  - pixel AP 0.391 [0.359, 0.420];
  - full-resolution reference AUPRO 0.879 (12 categories).
- **By category:**
  - strongest: pipe_fryum, chewinggum and pcb4, with image AUROC ≥ 0.990;
  - weakest: capsules (image AUROC 0.721, AUPRO 0.700) and macaroni2 (image AUROC 0.742), two of VisA's four multi-instance categories. The other two, candle and macaroni1, reach 0.964 and 0.934.
  - All other categories range from 0.922 to 0.995.
- **Threshold metrics are unreliable** for a decision rule estimated from only 45–90 held-out normal images: image F1 ranges from 0.29 to 0.98 across categories, and in pcb1 it moves between 0.29 and 0.87 depending on the resampled threshold.
- **The model is light:** scoring takes 12.7–27.3 ms per image (model-side, batch 1, RTX 3050 laptop GPU), with at most 457 MiB of GPU memory.

## 2. Setup

| Item | Value |
|---|---|
| Data | VisA (Zou et al., ECCV 2022), official 1-class split `split_csv/1cls.csv` (SHA-256 `a48557e6…`). Test set: 2,162 images (962 normal, 1,200 anomalous), 150–201 per category |
| Training | 90% of each category's training normals (seed 0); the other 10% are the held-out normals, used for thresholds and for the stage-3 proxy. No anomalous image is used for training, selection or thresholds |
| Model | the configuration above; 12 models, one per category, fitted once in stage 3. Bank size 41,472–83,456 patches × 384 dims (60.8–122.2 MB) |
| Thresholds | 99th percentile of the held-out normal image scores, and of the per-image map maxima |
| Metrics | image AUROC and AP; pixel AUROC and AP; AUPRO up to FPR 0.3 (8-connected regions, equal region weight); F1, precision and recall at the thresholds. Evaluated at 256×256, with masks binarised and resized nearest-neighbour |
| Uncertainty | B = 2000 stratified resamples of whole images per category, seed `SeedSequence([0, category index])`, percentile intervals. Category means are computed within each resample. Pixel metrics use validated histogram binning (maximum difference from the exact metrics ≤ 1e-4 by construction of the check) |
| Protocol | `protocol/protocol.json` SHA-256 `ca80b34f799dc635b7b319362ffa3cd82dab1da6102f53d4db3003dadc0415b0` (amendment 4). Every earlier version is kept with its hash (v1 `579ad796…`, amendment 1 `cbdd99f6…`, amendment 2 `339f360a…`, amendment 3 `0de167d3…`) |
| Code | stage 3 `e9f4302c…`; stage 4 `73e954f5…` (two default-valued config keys made explicit); stage 5 `643257de…` (adds `src/final_analysis.py`). Each has a snapshot in `code_snapshots/` |

**How the configuration was fixed:**
- **Stage 3 (proxy validation):** the configuration was fixed by the user's directive (amendment 3) and validated on synthetic defects made from held-out normals. It was not selected from alternatives.
- **Stage 4:** scored the 12 frozen stage-3 models on the test set once, without refitting (Option A, amendment 4). The model hashes equal `protocol/stage4_frozen_checkpoints.sha256`, and all 12 jobs logged "loaded fitted model".
- **After seeing results:** no setting, threshold or metric was changed after any test result was seen.

## 3. Results per category (OFFICIAL TEST)

Point values are exact. The brackets give 95% bootstrap intervals. † marks a test set already seen in the pre-protocol trial (§8).

| Category | n test (anom.) | Image AUROC | Image AP | Pixel AUROC | Pixel AP | AUPRO@0.3 (256 px) | AUPRO@0.3 full-res ref. |
|---|---|---|---|---|---|---|---|
| candle | 200 (100) | 0.964 [0.940, 0.983] | 0.967 [0.946, 0.985] | 0.989 [0.985, 0.993] | 0.212 [0.158, 0.273] | 0.949 [0.922, 0.967] | 0.965 |
| capsules | 160 (100) | 0.721 [0.640, 0.797] | 0.854 [0.807, 0.896] | 0.974 [0.958, 0.985] | 0.566 [0.445, 0.671] | 0.700 [0.635, 0.762] | 0.705 |
| cashew | 150 (100) | 0.953 [0.919, 0.979] | 0.977 [0.960, 0.990] | 0.989 [0.984, 0.993] | 0.585 [0.364, 0.694] | 0.930 [0.910, 0.949] | 0.927 |
| chewinggum | 150 (100) | 0.993 [0.981, 1.000] | 0.997 [0.992, 1.000] | 0.988 [0.981, 0.993] | 0.597 [0.512, 0.681] | 0.844 [0.794, 0.887] | 0.725 |
| fryum | 150 (100) | 0.922 [0.878, 0.957] | 0.964 [0.944, 0.980] | 0.964 [0.957, 0.972] | 0.464 [0.372, 0.545] | 0.850 [0.801, 0.894] | 0.849 |
| macaroni1 | 200 (100) | 0.934 [0.898, 0.965] | 0.933 [0.891, 0.967] | 0.990 [0.986, 0.993] | 0.088 [0.056, 0.131] | 0.942 [0.915, 0.964] | 0.944 |
| macaroni2 | 200 (100) | 0.742 [0.673, 0.806] | 0.740 [0.674, 0.807] | 0.972 [0.962, 0.980] | 0.034 [0.023, 0.056] | 0.869 [0.808, 0.919] | 0.897 |
| pcb1 | 200 (100) | 0.937 [0.903, 0.966] | 0.926 [0.882, 0.964] | 0.997 [0.994, 0.998] | 0.854 [0.707, 0.915] | 0.916 [0.894, 0.939] | 0.919 |
| pcb2 | 200 (100) | 0.926 [0.887, 0.961] | 0.918 [0.862, 0.965] | 0.986 [0.980, 0.990] | 0.106 [0.065, 0.173] | 0.886 [0.849, 0.923] | 0.901 |
| pcb3 † | 201 (100) | 0.941 [0.906, 0.969] | 0.942 [0.907, 0.970] | 0.988 [0.983, 0.992] | 0.191 [0.096, 0.392] | 0.866 [0.820, 0.908] | 0.892 |
| pcb4 | 201 (100) | 0.990 [0.979, 0.997] | 0.990 [0.978, 0.997] | 0.985 [0.982, 0.988] | 0.415 [0.343, 0.487] | 0.882 [0.860, 0.903] | 0.883 |
| pipe_fryum † | 150 (100) | 0.995 [0.986, 1.000] | 0.997 [0.994, 1.000] | 0.992 [0.989, 0.994] | 0.586 [0.426, 0.691] | 0.942 [0.925, 0.960] | 0.947 |
| **Mean, all 12** | | 0.918 [0.906, 0.929] | 0.934 [0.924, 0.944] | 0.985 [0.982, 0.986] | 0.391 [0.359, 0.420] | 0.881 [0.870, 0.893] | 0.879 |
| **Mean, 10 untouched** | | 0.908 [0.895, 0.922] | 0.927 [0.915, 0.938] | 0.983 [0.981, 0.985] | 0.392 [0.357, 0.417] | 0.877 [0.864, 0.889] | 0.871 |

**Reading notes:**
- **Pixel AUROC versus pixel AP:** pixel AUROC is high everywhere (0.964–0.997), while pixel AP is low and very variable (0.034–0.854). Defect pixels are a small fraction of all pixels, so even a low false-positive rate produces many false-positive pixels per true defect pixel. AUROC normalises those false positives by the large number of normal pixels; AP does not.
- **Macaroni categories:** the pixel AP of macaroni1 (0.088) and macaroni2 (0.034) shows the most extreme case of this.
- **AUPRO precision:** AUPRO differences below about 0.01 are not interpreted, because AUPRO is computed at 256 px (§5).

## 4. Primary results and the robustness rule

**Protocol rule:** a conclusion is stated only if the 12-category and 10-untouched-category results agree.

**Operational definition** (fixed in `src/final_analysis.py` after the stage-4 point means had been seen, but before any interval was computed): the results agree when each mean lies inside the other's 95% interval.

| Primary metric | Mean, 12 categories [95% CI] | Mean, 10 untouched [95% CI] | Each mean inside the other's CI? | Statement |
|---|---|---|---|---|
| img_auroc | 0.9181 [0.9064, 0.9291] | 0.9082 [0.8946, 0.9216] | yes | robust |
| aupro | 0.8813 [0.8704, 0.8929] | 0.8768 [0.8644, 0.8895] | yes | robust |

**Conclusion:** both primary results are **robust** under this rule. Including or excluding the two test-exposed categories (pcb3, pipe_fryum) does not change them beyond sampling uncertainty.

## 5. Localisation at full resolution (reference column)

**Method:**
- Each 256-px anomaly map is upsampled bilinearly to its image's original size.
- AUPRO regions are then the 8-connected components of the full-resolution mask.
- AUPRO is computed with per-region histograms over 16,384 threshold edges.

**Validation of the method:**
- At 256 px, the same procedure reproduces the exact AUPRO to within 1.6e-6 in every category.
- It agrees with an independent full-resolution reference computed in the earlier review. That reference had the 256-px AUPRO 0.014–0.032 too low on pcb3 and 0.004–0.008 too low on pipe_fryum; here it is low by 0.026 and 0.005.

**Results:**
- **Means:** full-resolution AUPRO is 0.879 (12 categories) and 0.871 (10), against 0.881 and 0.877 at 256 px.
- **Above 0.01:** the per-category differences exceed 0.01 in candle (+0.016), macaroni2 (+0.028), pcb2 (+0.015), pcb3 (+0.026) and **chewinggum (−0.120)**.
- **Chewinggum** is the largest difference. A diagnostic, added after results were seen and therefore exploratory (`results_final_analysis/diagnostics/aupro_fragmentation.txt`), shows why:
  - 62 well-detected full-resolution defect regions split into many tiny 256-px regions (up to 13 each, median 3 px);
  - each fragment counts as a region, which inflates the 256-px AUPRO;
  - another 38 full-resolution regions vanish at 256 px.
- **Interpretation:** this is the region-fragmentation limitation recorded in the protocol (§4 of `protocol/EVALUATION_PROTOCOL.md`). For chewinggum, the full-resolution value (0.725) is the more faithful localisation figure.

## 6. Threshold-based metrics and their sensitivity

**How thresholds were set and tested:**
- Thresholds follow the protocol rule: the 99th percentile of 45–90 held-out normals.
- To show their stability, the thresholds were re-estimated on 2000 resamples of the held-out normals only.
- F1 was then evaluated at those thresholds. This is a descriptive analysis; nothing was re-tuned.

| Category | Image threshold [95% over held-out resamples] | Image F1 at threshold | Image F1 over threshold interval | Pixel F1 at threshold | Pixel F1 at pixel-threshold interval ends |
|---|---|---|---|---|---|
| candle | 1.431 [1.213, 1.527] (n held-out 90) | 0.790 [0.720, 0.852] | 0.730–0.893 | 0.276 [0.221, 0.326] | 0.184 / 0.282 |
| capsules | 2.293 [2.230, 2.297] (n held-out 54) | 0.597 [0.496, 0.684] | 0.587–0.626 | 0.578 [0.490, 0.645] | 0.547 / 0.574 |
| cashew | 1.731 [1.509, 1.733] (n held-out 45) | 0.765 [0.693, 0.830] | 0.765–0.884 | 0.595 [0.410, 0.678] | 0.528 / 0.595 |
| chewinggum | 1.645 [1.488, 1.741] (n held-out 45) | 0.964 [0.936, 0.990] | 0.958–0.980 | 0.269 [0.200, 0.359] | 0.209 / 0.305 |
| fryum | 1.765 [1.517, 1.830] (n held-out 45) | 0.758 [0.684, 0.824] | 0.742–0.870 | 0.457 [0.380, 0.526] | 0.508 / 0.423 |
| macaroni1 | 1.848 [1.457, 1.887] (n held-out 90) | 0.291 [0.182, 0.400] | 0.261–0.597 | 0.149 [0.086, 0.203] | 0.097 / 0.143 |
| macaroni2 | 1.912 [1.728, 1.947] (n held-out 90) | 0.325 [0.211, 0.427] | 0.286–0.486 | 0.089 [0.055, 0.126] | 0.071 / 0.088 |
| pcb1 | 1.956 [1.501, 2.490] (n held-out 90) | 0.553 [0.443, 0.645] | 0.291–0.871 | 0.795 [0.670, 0.853] | 0.455 / 0.693 |
| pcb2 | 1.607 [1.496, 1.796] (n held-out 90) | 0.786 [0.717, 0.852] | 0.631–0.831 | 0.170 [0.115, 0.267] | 0.158 / 0.163 |
| pcb3 † | 1.581 [1.507, 1.632] (n held-out 90) | 0.788 [0.716, 0.852] | 0.704–0.856 | 0.199 [0.133, 0.292] | 0.182 / 0.205 |
| pcb4 | 1.631 [1.406, 1.678] (n held-out 90) | 0.944 [0.908, 0.975] | 0.921–0.947 | 0.430 [0.388, 0.467] | 0.266 / 0.438 |
| pipe_fryum † | 1.411 [1.327, 1.413] (n held-out 45) | 0.980 [0.959, 0.995] | 0.966–0.980 | 0.523 [0.366, 0.610] | 0.476 / 0.526 |

**Observations:**
- Image F1 at the protocol thresholds ranges from 0.29 (macaroni1) to 0.98 (pipe_fryum).
- **pcb1 is the extreme case.** Its threshold interval [1.501, 2.490] reaches up to the score of one unusual held-out normal: the image with debris on the background, identified in the stage-3 audit, scores 2.49. Depending on whether that image is in the resample, image F1 moves between 0.29 and 0.87.
- **Consequence:** the threshold-free metrics (AUROC, AP, AUPRO) are the reliable summary. Any deployment threshold would need far more normal images, or a site-specific calibration, and must never be set on test data.

## 7. Published context (not a comparison; D-01)

These numbers are official VisA test results reported by other groups, under setups that differ from this project's. They are given for orientation only.

| Method (source) | Backbone / input | Image AUROC | Pixel AUROC | AUPRO@0.3 |
|---|---|---|---|---|
| PatchCore (Zou et al., ECCV 2022, Table 6) | WRN-50; input not stated | 92.4 | 98.4 | not reported |
| PatchCore, anomalib (Baitieva et al., arXiv:2503.23451, Table 4) | WRN-50-2, layers 2+3, coreset 0.1, 256 px, no crop | 90.3 | not reported | 86.3 |
| PatchCore (Batzner et al., WACV 2024, Tables 2 and 12) | WRN-101, coreset 0.01, 224 px | 94.3 | not found | 79.7 |
| PaDiM (Zou et al., ECCV 2022) | ResNet-50 | 87.8 | 93.1 | not reported |
| EfficientAD-S (Batzner et al., WACV 2024) | PDN, 256 px | 97.5 | not found | 93.1 |
| AnomalyDINO-S, full-shot (Damm et al., WACV 2025) | DINOv2 ViT-S, 448 px | 97.2 | 98.7 | 95.0 |

**How this project differs:**
- **Backbone:** ResNet18; no verified published VisA result exists for this backbone.
- **Preprocessing:** a 256×256 squash resize with no crop.
- **Image score:** the plain maximum patch distance, without the reweighting.
- **Evaluation:** at 256 px with 8-connected regions.

Placing this project's 91.8 image AUROC and 88.1 AUPRO alongside the table supports no ranking claim.

Full references and verification levels are in `reports/IMPROVEMENT_RESEARCH.md` §7.

## 8. Limitations and disclosures

1. **Historical test exposure.** The pre-protocol trial evaluated baseline methods on the official test sets of **pcb3 and pipe_fryum**. Their results are in `results/` and are not used here.
   - The project's history is therefore **not fully test-isolated** for these two categories.
   - Every summary is reported for all 12 categories and for the 10 untouched ones. The primary conclusions pass the robustness rule (§4).
2. **Single method (D-01).** No conclusion about other methods can be drawn. The original plan to compare a CAE, PaDiM and PatchCore was dropped by amendment 3, before stage 3.
3. **Configuration not selected.** The configuration was fixed by directive and validated on synthetic defects. No alternative was evaluated.
4. **The synthetic-proxy validation was only moderately predictive** (diagnostic only; never used for any choice):

   | Metric | Categories | Spearman ρ | Kendall τ |
   |---|---|---|---|
   | img_auroc | 12 | 0.608 | 0.455 |
   | img_auroc | 10 untouched | 0.564 | 0.467 |
   | aupro | 12 | 0.427 | 0.333 |
   | aupro | 10 untouched | 0.406 | 0.333 |

   - Capsules was weak on both the proxy (image AUROC 0.70) and the test set (0.72).
   - The proxy underestimated the PCB categories: 0.82–0.89 on the proxy against 0.93–0.99 on test.
   - It missed macaroni2, which scored 0.95 on the proxy and 0.74 on test.
   - The proxy's known placement limitations for capsules and shadows are recorded in amendments 2 and 3.
5. **Deviations** (`reports/DEVIATION_LOG.md`):
   - **DEV-01:** a pre-stage-4 test-suite run read the test-split metadata and decoded 5 pipe_fryum test masks. No model saw test data.
   - **DEV-02:** the stage-4 equivalence check exceeded its pre-registered 1e-4 tolerance (held-out scores differ by 2–6e-4).
     - **Cause:** batch 8 against batch 1 numerics.
     - **Ruled out:** inputs and models are identical.
     - **Effect:** thresholds change by ≤ 2.6e-4.
     - **Action:** no refit or rerun.
6. **Uncertainty scope.** The intervals cover test-set sampling only. Each model is a single seed-0 fit, and cuDNN is not deterministic, so training-seed variability is not included.
7. **Small held-out sets.** Thresholds come from 45–90 normals, so F1, precision and recall are unstable (§6).
8. **AUPRO resolution.** The 256-px AUPRO can differ from a full-resolution reference by up to 0.12 (chewinggum; §5).
9. **Latency** is model-side only: host-to-device copy, model, nearest-neighbour search, map and copy back, at batch 1 on pre-decoded images. It is not end-to-end or production throughput.
10. **Reproducibility infrastructure.**
    - The project is not under version control. Code snapshots with SHA-256 are kept in `code_snapshots/`.
    - The trial image cache was deleted at about 11:55 without a record, then rebuilt in stage 4.
    - Six trial checkpoints were moved, byte-identical, to `D:\Industrial-Anomaly-Detection-Archive`.
11. **Post-hoc analyses.** The chewinggum fragmentation diagnostic (§5) and the pcb1 outlier interpretation (§6) were made after results were seen. They are explanatory only.

## 9. Reproducibility and artifacts

| Artifact | Location | Integrity |
|---|---|---|
| Stage-4 outputs (scores, float32 maps, metrics, logs, trace) | `results_final/` (read-only) | `results_final/manifest.sha256` (93 files), SHA-256 `c0b0d87d…` |
| Rebuilt test image cache | `cache/visa_256/` (read-only) | `results_final/cache_visa_256.sha256`, `ae19a345…` |
| Stage-5 analysis (intervals, bootstrap samples, tables, diagnostic) | `results_final_analysis/` (read-only) | `results_final_analysis/manifest.sha256` (18 files), SHA-256 `29d4b200c0827df73fa4465f8d6bac9052882bccf18fc7246815bfe7346f996f` |
| Frozen models | `checkpoints/validation/patchcore_r18/p3_r0.1/` and copies in `checkpoints/final/patchcore_r18/` | `protocol/stage4_frozen_checkpoints.sha256` |
| Stage-4 run and decisions | `reports/STAGE4_RUN_RECORD.md`, `results_final/STAGE4_APPROVAL.json`, `pre_registration.json`, `equivalence_check.json` | — |
| Protocol history | `protocol/` (five versions, amendments 1–4) | `.sha256` files |
| Stage-3 proxy validation and audit | `results_validation/`, `results_validation/audit_stage3/` | `audit_manifest.json` |

**Commands:**
- **Stage 4:** `OPENBLAS_NUM_THREADS=1 D:\venvs\visa-patchcore\Scripts\python.exe -u run.py --methods patchcore_r18 --results-dir results_final --checkpoint-dir checkpoints/final`
- **Stage 5:** `OPENBLAS_NUM_THREADS=1 D:\venvs\visa-patchcore\Scripts\python.exe -u -m src.final_analysis`. It writes a new `results_final_analysis/` and refuses to overwrite an existing one.
- **Tests:** 72 passed, excluding the 4 dataset tests that read test-split files (amendment 4, item 7).

**Environment:** Python 3.13.5, torch 2.11.0+cu128, CUDA 12.8, cuDNN 91900, NumPy 2.5.5, SciPy 1.18.1, scikit-learn 1.10.0, Pillow 13.0.0, on an NVIDIA RTX 3050 6 GB Laptop GPU with Windows 11.

## 10. Conclusions

**For the configuration evaluated (PatchCore, ResNet18, 256 px) on the official VisA 1-class test set:**
1. **Detection:** mean image AUROC is 0.918 [0.906, 0.929], and 0.908 [0.895, 0.922] without the two test-exposed categories.
2. **Localisation:** mean AUPRO@0.3 is 0.881 [0.870, 0.893], and 0.877 [0.864, 0.889] without them. Both results are robust to excluding those categories.
3. **Category spread:** performance is uneven. Two of the four multi-instance categories are the clear weakness: capsules has image AUROC 0.721, and macaroni2 has image AUROC 0.742 with pixel AP 0.034. The other ten categories range from 0.922 to 0.995.
4. **Thresholds:** the protocol's held-out-normal thresholds give unstable F1, so the threshold-free metrics should be used to summarise this model.

**Next steps** (none is approved):
- the deferred improvement experiment E1, which now could only be exploratory, since the test set has been seen;
- a seed study;
- version control.
