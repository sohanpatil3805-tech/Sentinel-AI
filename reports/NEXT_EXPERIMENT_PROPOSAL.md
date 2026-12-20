# Proposal: experiment E1, image-score aggregation and input resolution for weak VisA categories (NOT APPROVED, NOT RUN)

**Status:** this is a proposal only. Running it needs the user's explicit approval and a new protocol amendment (amendment 4), written **before** any E1 artifact is produced. Nothing here has been executed.

**Frozen baseline:**
- **Model:** the stage-3 PatchCore ResNet18 `p3_r0.1_nn`, as checkpointed in `checkpoints/validation/patchcore_r18/p3_r0.1/` under protocol `0de167d3…`.
- **Records:** its stage-3 records are not modified, rerun or replaced. E1 only rescores the frozen checkpoints on a new proxy, as a reference.

**Labels used below:**
- **[Verified]** is from project artifacts.
- **[Literature]** is from `IMPROVEMENT_RESEARCH.md`.
- **[Estimate]** is not measured.

## 1. Research question

> On VisA's weakest categories (capsules, pcb1–4), is the frozen baseline limited mainly by **how patch scores are aggregated into an image score**, or by **input resolution**? Does either change improve proxy detection of small, low-contrast synthetic defects without degrading the other seven categories?

## 2. Why this experiment is necessary

- **[Verified]** Normal and defect image scores overlap heavily in the weak categories, with d′ of 0.8–1.5 against 2.2–4.2 elsewhere.
  - The misses are mainly small, low-contrast spot and scratch defects.
  - The false alarms are normals with high maximum patch scores (clutter, debris, pose).
- **[Literature]** Two levers address these two mechanisms, and both are cheap:
  - aggregation (top-k mean or Eq. 7 reweighting), from Damm et al. 2025 Table 10 and Roth et al. 2022;
  - resolution, from Santos et al. 2023 Table 6 and Baitieva et al. 2025.
- **[Verified]** Stage 3 tested no alternatives: its single candidate was confirmed, not selected. So it cannot say whether the baseline is near the limit of its design.
- **Why these and not bigger changes:** larger changes (DINOv2, training-based methods) cost more, add tuning surface, and do not isolate a cause (`IMPROVEMENT_RESEARCH.md` §4).

## 3. Arms (one factor changed per arm; all pre-registered)

| Arm | Model (bank) | Input | Image score | New fits | Purpose |
|---|---|---|---|---|---|
| **B0** (reference) | frozen stage-3 checkpoints | 256 | max patch NN distance (as frozen) | 0 | the baseline, rescored on the new proxy |
| **A1** | frozen stage-3 checkpoints | 256 | mean of the top 1% patch distances (k = ⌈0.01 · 1024⌉ = 11 on the 32×32 grid) | 0 | aggregation, local-to-global |
| **A2** | frozen stage-3 checkpoints | 256 | PatchCore Eq. 7 reweighting, b = 9 (existing `reweighted_image_scores`) | 0 | aggregation, density-aware |
| **R1** | new ResNet18 fit, otherwise identical settings | 384 | max patch NN distance | 12 | resolution |

**Defined but not part of the primary analysis:** the secondary variants R1-A1 and R1-A2 come free from the R1 banks. They are reported as exploratory.

**Excluded, with reasons in §10:** WRN-50, DINOv2, foreground masking, generator v4 and training-based methods.

## 4. Categories

- **All 12 categories are evaluated in every arm.** No category is dropped after any result is seen.
- **Primary subset W5:** capsules, pcb1, pcb2, pcb3, pcb4. These were chosen from stage-3 proxy results **before** this proposal, as disclosed in §8.
- **Control subset S7:** candle, cashew, chewinggum, fryum, macaroni1, macaroni2, pipe_fryum.

## 5. Data splits and isolation safeguards

1. **Fit data:** exactly the stage-3 fit split, the 90% of training normals (seed 0, `split_train_val`).
   - R1 needs a **384-px training-only cache**, built by the existing `ensure_training_cache` path at `IMAGE_SIZE = 384`, which raises if any anomaly or test image appears.
2. **Evaluation data:** a **new proxy, `proxy_384_seed1`**, generated from the same 864 held-out normals.
   - It is decoded from the original JPEGs at 384×384 (Pillow bilinear, as in the protocol).
   - It uses generator v3 code with **seed 1** (not 0) and area limits scaled by (384/256)² = 2.25, i.e. 27–3600 px, so that defects keep their size relative to the image.
   - Every other rule is unchanged: the five defect types, the visibility thresholds and the masks of changed pixels.
   - The scaled sizes and the seed are a generator setting, and amendment 4 must record them.
3. **Why a fresh seed:** the stage-3 seed-0 proxy has already been examined in the audit. A fresh seed avoids testing hypotheses on the defects that suggested them (§8).
4. **No test data:** no test image, label or mask is read. The existing runtime guards (disjoint held-out, fit and test sets; training-only cache) apply. The new proxy's held-out paths must equal the stage-3 held-out paths, which the code already checks.
5. **Frozen artifacts stay untouched:** the stage-3 proxy (`cache/proxy_256/`) and all stage-3 results remain unchanged. E1 writes only to `results_e1/`, `checkpoints/e1/` and `cache/*_384*`.

## 6. Scoring protocol for a shared evaluation

- **B0, A1 and A2 (256-px models):** each proxy image (384²) is resized to 256² with Pillow bilinear and scored. The resulting 256² map is upsampled bilinearly to 384² for the pixel metrics.
- **R1:** scores the 384² images directly.
- **Evaluation resolution:** 384² for all arms, with masks at 384², and AUPRO regions as the 8-connected components at 384².
- **Disclosure:** the 384→256 downscale for the 256-px arms differs slightly from stage 3, where JPEGs were resized straight to 256. This is why B0 is rescored, and why stage-3 numbers are not reused for comparison.

## 7. Metrics and statistical analysis

- **Metrics (as in the protocol):**
  - image AUROC and AP;
  - pixel AUROC and AP;
  - AUPRO@0.3;
  - S = ½·image AUROC + ½·AUPRO;
  - per-defect-type image AUROC against all normals;
  - median latency and resource peaks.
- **Primary endpoint:** the paired difference in mean image AUROC over W5, arm minus B0. Image AUROC is used because the diagnosed weakness is at image level, and the aggregation arms cannot change the pixel metrics.
- **Key secondary endpoints:**
  - ΔAUPRO over W5 (R1 only);
  - Δ spot-defect AUROC over W5;
  - ΔS over all 12 categories.
- **Non-inferiority:** the mean Δ image AUROC over S7 must have a lower 95% bound above −0.01.
- **Bootstrap:** B = 2000 stratified image resamples per category, with seed `SeedSequence([1, category index])`, a new seed root for E1 recorded in the amendment. The same indices are used for all arms. The category mean is taken within each resample, with percentile intervals.
- **Multiplicity:** there are three primary comparisons (A1, A2 and R1 against B0). They are tested with Holm–Bonferroni at a family-wise α = 0.05: the smallest p-value is tested at 0.0167, then 0.025, then 0.05. Each test uses the bootstrap percentile interval at the matching confidence level, and an arm passes when its lower bound is above 0.
- **Decision rule:** a candidate is recommended for stage 4 only if **all** of the following hold:
  1. it passes the primary test;
  2. it passes the non-inferiority test on S7;
  3. it qualifies under the existing protocol selection rule over all 12 categories: the paired 95% CI of ΔS lies above 0; if several qualify, the highest S wins, and within 0.002 the lower latency wins.

  Otherwise the frozen baseline remains the sole stage-4 configuration. A recommendation is not approval, and any change still needs an amendment before stage 4.
- **Exploratory analyses (labelled as such):**
  - R1-A1 and R1-A2;
  - per-category effects;
  - effects excluding defects made on capsules fallback images;
  - a repeat on the stage-3 seed-0 proxy for the 256-px arms only.

## 8. Threshold calibration without test leakage

- **Thresholds:** as in the protocol, the 99th percentile of each arm's **held-out normal** image scores and per-image map maxima.
  - They are computed and stored for every arm, because stage 4 would need them.
  - They come only from training normals.
- **Not decision-relevant:** proxy F1 at these thresholds is in-sample for the normals, since the same held-out normals are in the proxy. It is reported for information and is never used for a decision.
- **Uncertainty:** a bootstrap interval of the threshold over the held-out normals is reported (review F-09).
- **What is never done:** calibration on proxy defects or on test data.
- **Disclosure of the remaining circularity:** W5 and the two hypotheses were chosen after looking at seed-0 proxy results. The fresh seed-1 defects reduce, but do not remove, this dependence, because the normals are shared. The report must say so.

## 9. Artifacts, checkpoints, reproducibility and provenance

- **Before the run:**
  - amendment 4 is written and hashed;
  - the code changes (top-k scoring, a resolution parameter, the 384 proxy builder, shared-proxy evaluation, map retention, the NumPy batch-copy fix, and a code fingerprint that includes `run_validation.py`) are reviewed;
  - the test suite passes and its output is archived;
  - a code snapshot is preserved (review F-03: version control, or a hashed zip).
- **Per job:** the record holds the configuration, code and protocol hashes, environment versions, the proxy content hash, seeds, resources and latency.
  - **Anomaly maps are retained** as float16 (review F-06).
  - Checkpoints go to `checkpoints/e1/<arm>/<category>.pt` with SHA-256.
  - B0, A1 and A2 load the **frozen** stage-3 checkpoints read-only, after verifying their SHA-256 against `audit_stage3/provenance_audit.md`.
- **Determinism gate (first step):** before any new-proxy work, B0 rescores the **stage-3 seed-0 proxy** for one category (candle) and one weak category (capsules). The scores must match the saved `proxy_scores.npz` to max |Δ| ≤ 1e-4, and image AUROC must be identical to 4 decimals. If not, E1 stops: the checkpoints or code do not reproduce stage 3 (cuDNN nondeterminism is expected to stay below this tolerance, but that is **unverified**).
- **Outputs:** an `e1_manifest.json` with SHA-256 for every output, and a report labelled "E1 PROXY VALIDATION, not test results".

## 10. Early-stopping and failure criteria

These are operational only. There is no stopping on interim results: every arm runs on all 12 categories before any comparison is computed.

| Condition | Action |
|---|---|
| Determinism gate fails (§9) | stop; investigate; report |
| Free commit below the step's estimated peak + 1000 MB for 20 min | step not started (`not_started.json`); run stops; resume later |
| Any memory failure | run stops; it is recorded; it is never retried with identical settings; a changed setting is a documented deviation |
| An R1 fit takes more than 3× its estimate | continue, as time is not a failure; record it |
| Any category fails permanently | no recommendation is made; the report says which arm or category is missing |
| Proxy-generation checks fail (spec, determinism, foreground fallbacks reported) | stop before any scoring |

## 11. Resource estimates (laptop: RTX 3050 6 GB, 16 GB RAM, Windows commit-limited)

These are estimates scaled from stage-3 measurements, where the R18 256-px process commit was ≤ 2.78 GB, GPU reserved ≤ 380 MB, and fit, scoring and metrics totalled 1,311 s, 63 s and 258 s.

| Step | Time | Peak process commit | VRAM | Disk |
|---|---|---|---|---|
| Determinism gate (2 categories, rescoring) | ~2 min | ≤ 2.8 GB | < 0.4 GB | — |
| 384 training cache (7,795 images) and 384 proxy (2,592 images), CPU | ~20–40 min (JPEG decoding dominates; unmeasured) | < 1.5 GB | 0 | ~3.4 GB + ~1.5 GB |
| B0, A1, A2 scoring on the 384 proxy (12 categories; one pass gives all three scores) | ~10 min | ≤ 2.8 GB | < 0.4 GB | maps ~0.76 GB (float16) |
| R1 fits (12 categories, 384 px): coreset time ∝ N·M ≈ ×5 | ~1.7 h | ~3.3–3.8 GB (unverified) | < 1.5 GB | banks ~2.6 GB |
| R1 scoring (2,592 images at ~60–120 ms) | ~5 min | ~3.3–3.8 GB | < 1.5 GB | maps ~0.76 GB |
| Metric steps (4 arms × 12 categories, 384² maps, about 2.25× stage-3 pixels) | ~25–40 min | ≤ 3 GB (unverified) | 0 | < 0.1 GB |
| **Total** | **~3–3.5 h** | per-step gate: estimate + 1,000 MB, so up to about 4.8 GB free needed for R1 steps | — | **~9 GB** (71 GB free) |

**CPU:** the greedy coreset runs on the GPU in the current code. Decoding and the metric steps are single-threaded with `OPENBLAS_NUM_THREADS=1`.

**Execution constraint:**
- **[Verified]** free commit was 4,830 MB at review time and fell to 1,461 MB during stage 3.
- R1 steps need about 4.3–4.8 GB free at start, so heavy applications must be closed.
- The page file is not changed, by the user's instruction.

## 12. Comparison with the existing baseline

- **Stage-3 results stay as they are.** They remain the frozen record on the seed-0, 256-px proxy and are never overwritten or re-labelled.
- **Shared reference:** all E1 comparisons are against **B0 on the same new proxy**. That is the frozen model, not a refit, which removes proxy, seed and resolution differences from the comparison.
- **Continuity check:** the E1 report also lists B0's seed-1/384 numbers next to its stage-3 seed-0/256 numbers. It does not claim the two proxies are equivalent.
- **Published numbers** (official test sets) are never compared with E1 proxy numbers.

## 13. Experiment decision table (candidate approaches considered)

| Approach | Answers the research question? | Literature support (VisA) | New fits | Est. time | Est. disk | Commit risk | Extra approvals | Isolates one factor? | Decision |
|---|---|---|---|---|---|---|---|---|---|
| Top-1% mean aggregation (A1) | yes (aggregation) | moderate (few-shot DINOv2) | 0 | ~10 min | ~0 | low | code change | yes | **in E1** |
| Eq. 7 reweighting (A2) | yes (aggregation) | weak to moderate (claimed, not ablated) | 0 | included above | ~0 | low | none (existing code path) | yes | **in E1** |
| Resolution 384 (R1) | yes (resolution) | moderate to strong | 12 | ~2 h | ~6 GB | medium | code change, new caches | yes | **in E1** |
| WRN-50 backbone | partly (representation) | weak (MVTec only) | 12 | ~40 min | ~4.9 GB | high (near the gate) | amendment | yes | not in E1; possible E2 |
| DINOv2 ViT-S (AnomalyDINO) | partly (representation) | strong | 12 | unknown | unknown | unknown | weight download, new code | no (backbone, resolution and scoring change together) | follow-up study |
| Foreground masking | partly (clutter) | moderate (DINOv2) | 0–12 | low | low | low | new code, mask validation | yes | deferred until a mask is validated |
| Generator v4 proxy | no (measurement) | — | 0 | low | low | low | amendment | — | separate study; would confound E1 |
| EfficientAD and other training-based methods | no (new method) | strong | many | hours | moderate | unknown | large | no | out of scope |
| Larger coreset or no coreset | no (the paper shows 1–25% equivalent) | strong (against a benefit) | 12 | hours | large | high | — | yes | rejected |
| Per-category settings or alignment | — | weak | — | — | — | — | forbidden by the protocol | — | rejected |

**Total E1 size:** 12 new fits plus rescoring of the 12 frozen checkpoints, and 48 arm-category evaluations, for about 3–3.5 h. This is small next to the earlier 72- and 144-fit plans, and each arm answers a defined part of the question.

## 14. What approval would cover (checklist)

- [ ] Amendment 4 (arms, generator seed 1 at 384 px with scaled areas, endpoints, multiplicity, decision rule, bootstrap seed root 1).
- [ ] Code changes (§9), the test suite passing, and a code snapshot.
- [ ] Permission to load the frozen stage-3 checkpoints for inference on the proxy only.
- [ ] A run window with heavy applications closed (commit gate).
- [ ] Explicit confirmation that E1 does not touch test data and that stage 4 stays unapproved.
