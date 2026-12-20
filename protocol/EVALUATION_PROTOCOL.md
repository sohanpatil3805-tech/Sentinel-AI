# Evaluation protocol: VisA anomaly detection (PatchCore ResNet18 p3_r0.1)

**Frozen 2026-12-20; amendments 1–4 applied the same day, amendments 1–3 before any stage-3 fit and amendment 4 before any stage-4 run.** This file is a readable summary.

- **Binding version:** `protocol/protocol.json`, SHA-256 `ca80b34f799dc635b7b319362ffa3cd82dab1da6102f53d4db3003dadc0415b0` (also in `protocol/protocol.sha256`).
- **Original frozen file:** kept unchanged as `protocol/protocol_v1_frozen_2026-12-20.json` (SHA-256 `579ad796…ce622`).
- **Amendment 1 (unchanged):** `protocol/protocol_v2_amendment1_2026-12-20.json` (`cbdd99f6…f7276`) — synthetic-defect generator v2 → v3. See `protocol/AMENDMENT_1.md`.
- **Amendment 2 (unchanged):** `protocol/protocol_v3_amendment2_2026-12-20.json` (`339f360a…36fb97`) — reduced grid (72 fits), per-step commit gate, proxy caveats. See `protocol/AMENDMENT_2.md`.
- **Amendment 3 (unchanged):** `protocol/protocol_v4_amendment3_2026-12-20.json` (`0de167d3…ddba45`). Single-model scope: **PatchCore ResNet18 `p3_r0.1` only** (12 fits total, 1 per VisA category). See `protocol/AMENDMENT_3.md`.
- **Amendment 4 (binding):**
  - stage 4 scores the **12 frozen stage-3 checkpoints** (Option A, no refit; hashes in `protocol/stage4_frozen_checkpoints.sha256`);
  - two default-valued config keys were made explicit so `run.py` loads those checkpoints (code fingerprint `73e954f5…`);
  - a manual ≥ 5000 MB commit check is required before the start;
  - an equivalence check of held-out scores is required before any test metric is read;
  - experiment E1 is deferred;
  - the reporting scope D-01 (single method, no comparison claims) applies.
  See `protocol/AMENDMENT_4.md`.
- **Provenance:** every result records the protocol hash and a hash of the code (`src/provenance.py`).

This protocol was frozen before any stage-3 validation run and any stage-4 test run. It may change only by a dated, logged amendment, made before the stage it affects. It may never change after final test results have been seen.

## 1. Data roles

| Data | Source | Used for | Never used for |
|---|---|---|---|
| Fit | official training normals minus the held-out 10% (seed 0) | fitting models | anything else |
| Held-out normals | 10% of official training normals (seed 0) | thresholds; base of the proxy validation set | fitting |
| Proxy validation | held-out normals plus synthetic defects (`src/synthetic.py` v3, amendment 1) | stage-3 model selection only | final claims; it is not real validation data |
| Test | official 1-class test split | one final evaluation of frozen settings (stage 4) | choosing anything |

VisA's two-class splits are excluded, because their anomalies overlap the one-class test set.

## 2. Three result sets, always kept apart

1. **Trial.** Lives in `results/` and covers pipe_fryum and pcb3, run with the baseline settings on 2026-12-20. Its test results were seen before this protocol was frozen, but no selection used them. It stays unchanged and is reported only as the trial.
2. **Proxy validation.** Lives in `results_validation/` (stage 3). It holds every candidate's metrics on synthetic defects.
3. **Final test.** Lives in `results_final/` (stage 4). It is one fresh run of every frozen configuration on all 12 categories with the frozen code. Trial outputs are not reused.

Because the pipe_fryum and pcb3 test sets have already been seen, final results are reported both over all 12 categories and over the **10 untouched categories**. A conclusion is stated only if the two agree.

## 3. Thresholds and metrics

- **Thresholds**, set from held-out normals only:
  - image: the 99th percentile (numpy linear interpolation) of their image scores;
  - pixel: the 99th percentile of their per-image maximum map values.
  - A value counts as anomalous when it is above the threshold, compared in float64.
- **Primary metrics:**
  - detection: image AUROC, mean over categories;
  - localisation: AUPRO up to FPR 0.3, mean over categories.
- **Secondary metrics:**
  - image AP, pixel AP and pixel AUROC;
  - F1, precision and recall at the held-out thresholds;
  - inference latency, and peak GPU and commit memory.
- **Evaluation resolution:** 256×256. Masks are binarised (any nonzero value is a defect) and resized nearest-neighbour.

## 4. AUPRO region definition

**Decision:** an AUPRO region is an 8-connected component of the 256×256 ground-truth mask, and every region is weighted equally. This is the current definition, and the code path is the same for proxy and test.

**Justification**, from the completed review:

- **The problem:** resizing to 256 px splits some thin defects into several pieces. pipe_fryum has 367 regions at 256 px against 289 at full resolution.
- **The test:** the verifier computed a full-resolution reference AUPRO, with maps upsampled to the original size and regions taken at full resolution. Both 256-px definitions approximate that reference, with biases in opposite directions:
  - the current one, components of the 256-px mask;
  - the alternative, full-resolution regions carried down to 256 px.
- **Why the current one:** it kept the reference's two-category ranking and the alternative did not. It is also the usual convention at reduced resolution.
- **Why not instance ids:** VisA's instance ids are not the standard definition, since the official tools binarise masks, and they change the rankings.

**Safeguards:**

- Stage 5 adds a full-resolution reference AUPRO as a secondary column.
- AUPRO differences below about 0.01 are not interpreted.

## 5. Proxy validation (synthetic defects)

VisA's one-class split has no anomalous validation images, so model choices use synthetic defects on the held-out normals. **These are a proxy, not real validation data.**

| Item | Setting |
|---|---|
| Generator | `src/synthetic.py`, version 3 (amendment 1), seed 0 |
| Set per category | each held-out normal image plus 2 synthetic defects made from it |
| Defect families | scratch, spot, texture, cutpaste, missing, cycled so each is used about equally often |
| Size | 12–1600 px at 256×256 |
| Visibility | each pixel changes by at least 3; the mean change is at least 10 |
| Placement | on the object; in multi-object images on any object at least 10% the size of the largest (amendment 1) |
| Mask | exactly the single 8-connected region of changed pixels; all other pixels unchanged |
| Metrics | the same metric code as the test set |

After stage 4, the agreement between proxy rankings and test rankings is reported as a diagnostic, and is never used to choose anything.

## 6. Authorized configuration (amendment 3) and selection rule

**Single authorized model (12 fits total, 1 per VisA category):**

- **PatchCore ResNet18 (`p3_r0.1_nn`):**
  - Backbone: `resnet18` (frozen ImageNet weights)
  - Feature layers: `["layer2", "layer3"]` (384 concatenated channels)
  - Local neighborhood aggregation: `3` (3×3 average pooling, stride 1, same padding; shorthand `p3`)
  - Coreset sampling ratio: `0.1` (greedy k-center on 128-dim float16 random projections, `n_start = 10`, seed 0)
  - Image scoring: `nn` (max patch nearest-neighbor distance)
  - Anomaly map: bilinear upsample to 256×256, Gaussian blur `sigma = 4.0`
- **Removed by amendments 2 and 3:** PaDiM (`baseline`, `dims200`, `wrn50_dims100`), PatchCore WRN50 (`p3_r0.1`, `p3_r0.01`, `p5_r0.1`, `p5_r0.01`), CAE (`baseline`, `latent64`), PatchCore R18 (`p5_r0.1`, `p3_r0.01`, `p5_r0.01`, `reweighted`).
- **Not re-chosen:** thresholds and metric definitions; settings are never chosen per category.

**Selection rule** (unchanged structurally): because `patchcore_r18` has a single candidate (`p3_r0.1_nn`), stage 3 evaluates it across all 12 categories and confirms `p3_r0.1_nn` as the sole configuration.

## 7. Final test (stage 4)

- **What is run:** PatchCore ResNet18 `p3_r0.1` only (requires explicit user approval before starting stage 4).
- **How:** all 12 categories, run once into `results_final/`.
  - The frozen stage-3 models are scored, not refitted (Option A, amendment 4).
  - Driver: `run.py --methods patchcore_r18 --results-dir results_final --checkpoint-dir checkpoints/final`, run on copies of the hash-verified checkpoints; never with `--force`.
  - Before any test metric is read, each category's held-out normal scores must match the stage-3 proxy normal scores within 1e-4; otherwise the difference is recorded as a deviation.
- **Scope (D-01):** a single-method evaluation, with no method-comparison claims. Published results appear only as context, with the setup differences stated.
- **Afterwards:** no setting, threshold or method choice changes once a final result has been seen.
- **Memory failures:** they are recorded. A setting changed to make a job run is reported as a deviation for that job.

## 8. Confidence intervals (`src/bootstrap.py`)

- **Resamples:** 2000, with seed `SeedSequence([0, category index])` for each category.
- **Unit:** whole images, resampled with replacement within each category and stratified by label. Pixels are never resampled one by one, because they are correlated within an image, and AUPRO regions travel with their image.
- **Pairing:** every method of a category uses the same resampled indices, so method differences are paired.
- **Interval:** percentile 2.5–97.5. For the category mean, the per-category values are averaged within each resample.
- **Thresholds stay fixed**, so intervals cover test-sampling variability only. They do not cover threshold or training-seed variability.
- **Pixel metrics** come from per-image histograms over quantile bin edges: 16384 per class, plus extra edges where the two classes overlap, refined 4× once if needed.
  - Weighting is exact when every distinct score has its own bin, so binning is the only approximation.
  - Before use, the histogram metrics are checked against the exact metrics on explicitly duplicated datasets, with unit weights and two resamples, to a tolerance of 1e-4.
- **Point estimates** are always the exact metrics.
- **Strongest method:** the highest mean primary metric, judged separately for detection and localisation. It is called "strongest" only if the paired 95% interval of its difference from the runner-up excludes 0. Otherwise it is "statistically tied".

## 9. Reproducibility and memory rules

- **Seeds:** 0 for the split and models, 0 for the proxy generator, 0 for the bootstrap.
- **Recorded with every job:** full settings, the code hash and the protocol hash, and the environment versions (with `requirements.txt` alongside).
- **Nondeterminism:** cuDNN is not forced deterministic. An optional 3-seed study, run only if approved, measures training randomness separately from the bootstrap.
- **Memory (including amendment 2 per-step gates):**
  - one GPU job at a time;
  - `OPENBLAS_NUM_THREADS=1`;
  - at least about 5000 MB of free system commit before stage 3 or 4 starts. For stage 4 this is checked by hand, because `run.py` has no gate; 6000 MB is advisable (amendment 4);
  - before every stage-3 GPU or metric step, free commit must be at least estimated peak + 1000 MB (waits up to 20 min, then stops with exit code 2 without starting the step);
  - any memory failure stops the run immediately and is never retried with identical settings.

## 10. Prohibited

- Tuning any hyperparameter or threshold on test results.
- Choosing methods or variants after seeing final test results.
- Per-category settings.
- Rerunning the final test with changed settings, except for a documented memory failure.
- Using VisA's two-class splits.
