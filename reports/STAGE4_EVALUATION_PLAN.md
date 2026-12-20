# Stage 4 plan: one-time official VisA test evaluation (PLANNING ONLY, NOT APPROVED, NOT STARTED)

**Status:** this document is a plan. Stage 4 has **not** been started and **must not** start without the user's separate, explicit approval.

**How this plan was prepared:** without accessing any test image, label or result.

**Labels used below:**
- **Protocol:** a rule already in `protocol/protocol.json`.
- **Plan:** a proposal of this document.
- **Estimate:** not measured.

## 1. What stage 4 evaluates

**Scope approved 2026-12-20** (decision D-01, `DECISION_STAGE4_SCOPE.md`): PatchCore ResNet18 only. The stage-4 report states how well this one configuration performs and makes no comparison claims against other methods. Stage 4 itself is still not approved.

- **Configuration (protocol, amendment 3):** PatchCore ResNet18 `p3_r0.1`, image score `nn`. These are the exact stage-3 settings, recorded in every stage-3 record and checked against code hash `e9f4302c…`.
- **Categories (protocol):** all 12, fresh runs into `results_final/`. Trial results are **not** reused.
- **Fits (plan):** reuse the stage-3 checkpoints, or refit? The protocol says "fresh runs with the frozen code". Two readings exist, and the user must choose one before approval:

  | Option | What it does | Pro | Con |
  |---|---|---|---|
  | A (recommended) | Score the test set with the existing stage-3 checkpoints, verifying their SHA-256 (`audit_stage3/provenance_audit.md`) and config before use | evaluates exactly the models that were proxy-validated; no new fit; about 1.2 GB already on disk | needs a protocol clarification that "fresh run" means "fresh scoring into results_final/". **It also needs a code change (corrected 2026-12-20):** `run.py` refuses the stage-3 checkpoints, because their config has `neighbourhood` and `image_scoring` keys that `config.METHODS["patchcore_r18"]` lacks (see `FINAL_STAGE4_DECISION_BRIEF.md` §2) |
  | B | Refit all 12 with the frozen code and seed, then score | literal reading of "fresh runs" | cuDNN nondeterminism means the refitted banks may differ slightly from the validated ones; about 22 min of extra fitting |

- **If a further experiment is approved first** (see `NEXT_EXPERIMENT_PROPOSAL.md`):
  - the set of configurations entering stage 4 must be fixed **before** stage 4 starts, by an amendment;
  - the frozen stage-3 baseline is always included;
  - no configuration may be added or removed after any test result is seen.

## 2. Test-data access controls (plan)

1. **A single gatekeeper.** Only one stage-4 entry point may decode test images. The existing trial driver `run.py` (with `--results-dir results_final`) already does this through `src/data.load_category`. A dedicated `run_final.py` would be new code.
   - It refuses to run unless `results_final/STAGE4_APPROVAL.json` exists, containing the approval date, the approver, the protocol hash and the list of configurations.
   - The stage-3 code paths keep their runtime guards (training-only cache and disjointness check).
2. **Pre-registration snapshot**, written before the first test image is decoded, to `results_final/pre_registration.json`:
   - the protocol SHA-256 (`0de167d3…` or its approved successor);
   - the code fingerprint, including `run_validation.py` and the new driver;
   - the SHA-256 of every checkpoint to be used;
   - the SHA-256 of `split_csv/1cls.csv` (`a48557e6…`);
   - the list of configurations and categories;
   - this plan's SHA-256.
3. **Test cache:** `cache/visa_256/` was removed and must be rebuilt by the gatekeeper (`ensure_cache`, `CACHE_VERSION` 1) inside the approved run. It is test-bearing data.
   - mark it read-only after the build;
   - record its SHA-256;
   - never read it from any other script.
4. **Access log:** the driver appends every category whose test set it decoded, with timestamps, to `results_final/test_access_log.jsonl`. The audit later checks that each category was decoded once.
5. **Write-once outputs:** after each category finishes, its folder is hashed into `results_final/manifest.sha256`. Any rerun must be a documented deviation (protocol: memory failures only).
6. **No test-set peeking before or during the run:**
   - no printing of test metrics until all 12 categories have finished;
   - progress logs show only counts, timings and memory.

## 3. Leakage prevention (plan, consistent with the protocol)

| Risk | Control |
|---|---|
| Tuning on test | Every setting, threshold rule and metric definition is frozen in the protocol beforehand. Any analysis decided after seeing results is labelled **exploratory** (protocol `reporting.post_hoc`). |
| Threshold leakage | Thresholds use the protocol rule only: the 99th percentile of the **held-out normal** image scores and per-image map maxima. They are computed in the run from the held-out normals, never from test scores. |
| Re-running until it looks good | One pass. A rerun only after a recorded memory failure, with the changed setting reported as a deviation for that job. |
| Selecting categories or metrics after the fact | All 12 categories and all protocol metrics are reported, including weak ones. |
| Historical exposure (pcb3, pipe_fryum) | See §7. |
| Proxy contamination | Proxy results stay in `results_validation/`. Stage-4 tables never mix proxy and test numbers. |

## 4. One-time evaluation procedure (plan)

1. **Approval:** the user approves this plan and the option choice in §1, and an amendment records any clarification.
2. **Preflight:**
   - protocol and code hashes;
   - checkpoint hashes (option A);
   - free system commit ≥ 5,000 MB;
   - GPU idle, no other Python process;
   - disk ≥ 5 GB free.
3. **Write the pre-registration snapshot** (§2.2).
4. **For each category, sequentially, under the per-step commit gate:**
   1. build the test cache;
   2. verify that the held-out and test sets are disjoint;
   3. load the checkpoint (option A) or fit (option B);
   4. score the held-out normals to get the thresholds;
   5. score the test images at batch 1 with timing;
   6. save the image scores and the **anomaly maps**. These are kept, unlike in stage 3. The existing `run.py` path saves them as float32 (corrected 2026-12-20); float16 would need a code change.
   7. record the resources.
5. **Metric step, without torch,** per category. The existing `src/evaluate.py` computes the point metrics and thresholds only. The B = 2000 bootstrap below belongs to the protocol's stage-5 analysis, and its driver (`src/bootstrap.bootstrap_job` is implemented but called nowhere) still has to be written (corrected 2026-12-20):
   - image AUROC and AP;
   - pixel AUROC and AP;
   - AUPRO@0.3;
   - F1, precision and recall at the held-out thresholds;
   - B = 2000 stratified image bootstrap, `SeedSequence([0, category index])`.
6. **Stage 5:** the overall means, the 12- and 10-category summaries, the full-resolution reference AUPRO column, and the proxy-versus-test rank agreement (a diagnostic only).
7. **Freeze:** hash `results_final/` and write the stage-4 report.

**Resource estimate (estimate, from stage-3 records, not measured):**
- **Test-set size:** about 2,162 images in total, derived from the VisA paper's 10,821 images minus the 8,659 training images recorded in stage 3. The per-category test sizes were not read, to avoid touching test labels.
- **Scoring:** 13–28 ms per image, model-side, so about 1 min of model time in total. Decoding the full-resolution JPEGs for the test cache will dominate. It is not estimated here, because the trial's prepare timings belong to test-exposed categories.
- **Test-set sizes (derived, corrected 2026-12-20):** the VisA paper's per-category normal counts minus the stage-3 training counts give 50–101 test normals plus 100 anomalies per category, i.e. 150–201 test images per category, fewer than the 270 of the largest proxy sets.
- **Process commit:** ≤ 2.8 GB per GPU step, as measured in stage 3; the metric step needs ≤ 1.4 GB, as measured for 270 images.
- **No gate in `run.py`:** it has no commit gate, neither the 5,000 MB start check nor a per-step check (corrected 2026-12-20).
- **Disk (corrected 2026-12-20):**
  - about 0.57 GB for 2,162 float32 256×256 maps;
  - about 2.2 GB for the rebuilt `cache/visa_256/`, since `ensure_cache` caches every image of a category, training and test: 10,821 images × 196 KB;
  - about 1.2 GB for copies of the stage-3 checkpoints (option A);
  - under 50 MB for scores and bootstrap files.

  That is about 4 GB in total, against 71 GB free.
- **Time:** about 30–60 min including cache building (option A), or about 22 min more for option B.

## 5. Metric reporting (protocol and plan)

- **Primary metrics (protocol):**
  - detection: image AUROC, the mean over categories;
  - localisation: AUPRO up to FPR 0.3.
- **Secondary metrics (protocol):**
  - image AP, pixel AP, pixel AUROC;
  - F1, precision and recall at the held-out thresholds;
  - latency, and peak GPU and commit memory.
- **Per category (protocol):** every metric with its 95% bootstrap interval, together with the n of normal and anomalous test images.
- **Overall (protocol):**
  - the unweighted mean over all 12 categories with its 95% interval (category means averaged within each paired resample);
  - the mean over the **10 untouched categories**, likewise.
- **Robustness (protocol):** a conclusion is stated only if the 12- and 10-category results agree; otherwise it is marked **not robust**.
- **Additional (plan):**
  - **threshold sensitivity:** F1 at the held-out 99th percentile, and the bootstrap distribution of the threshold over the held-out normals only, to show how unstable a 45–90-image quantile is (review F-09);
  - **AUPRO:** the full-resolution reference column, as planned for stage 5;
  - **proxy versus test:** rank agreement as a diagnostic, never used for any choice.
- **Labels:** every table carries "OFFICIAL TEST (stage 4)". Trial, proxy and test numbers are never in one table (protocol `reporting.labels`).

## 6. Confidence intervals (protocol)

- **Resampling:** whole images within each category, stratified by label, B = 2000, percentile 2.5–97.5. The resample indices are shared by every configuration, so differences are paired.
- **Pixel metrics:** per-image histogram binning, validated against the exact metrics, tolerance 1e-4.
- **Scope:** the intervals cover test-set sampling only, with thresholds fixed. They do **not** cover training-seed variability (review F-07). If approved, the protocol's optional 3-seed study is reported separately.

## 7. The historical exposure of pcb3 and pipe_fryum

**Fact:**
- The pre-protocol trial evaluated CAE, PaDiM and PatchCore (R18 and WRN50) on the **official test sets of pcb3 and pipe_fryum**.
- Its results are in `results/`, and they were viewed before the protocol was frozen.
- No stage-3 decision used them: stage 3 had a single fixed candidate.

**Treatment (protocol and plan):**
1. **Report both summaries:** every overall result over all 12 categories **and** over the 10 untouched categories (candle, capsules, cashew, chewinggum, fryum, macaroni1, macaroni2, pcb1, pcb2, pcb4).
2. **Mark the two categories:** in per-category tables, pcb3 and pipe_fryum carry a footnote: "test set seen in the pre-protocol trial".
3. **Keep the trial separate:** trial numbers stay in their own section, labelled "trial (pre-protocol, test-exposed)", and are not averaged, compared in the same table, or used to support a stage-4 conclusion.
4. **Disclosure:** the final report states that the project's full history is not test-isolated for these two categories.

## 8. Comparison with published baselines (plan)

Published VisA 1-class results (official test sets, other groups) to cite as context. The full references and verification levels are in `IMPROVEMENT_RESEARCH.md` §7.

| Method | Source | Backbone / resolution | Image AUROC | Pixel AUROC | AUPRO@0.3 | Note |
|---|---|---|---|---|---|---|
| PatchCore | Zou et al., ECCV 2022 (VisA paper), Table 6 | WRN-50; resolution not stated | 92.4 | 98.4 | not reported | re-implementation by the dataset authors |
| PatchCore (anomalib) | Baitieva et al., arXiv:2503.23451 (2025), Table 4 | WRN-50-2, layers 2+3, coreset 0.1, 256 px, no crop | 90.3 | not reported | 86.3 | closest published setup to this project's, but the backbone differs |
| PatchCore | Batzner et al., WACV 2024 (EfficientAD), Tables 2 and 12 | WRN-101, 1% coreset, 224 px | 94.3 | not found | 79.7 | re-implementation |
| PaDiM | Zou et al., ECCV 2022, Tables 2/7/8 | ResNet-50 | 87.8 | 93.1 | not reported | re-implementation |
| EfficientAD-S | Batzner et al., WACV 2024 | PDN, 256 px | 97.5 | not found | 93.1 | original paper |
| AnomalyDINO-S (full-shot) | Damm et al., WACV 2025, Table 5 | DINOv2 ViT-S, 448 px | 97.2 | 98.7 | 95.0 | original paper |

**Key comparability facts:**
- No verified source reports PatchCore with **ResNet18** on VisA.
- The VisA paper reports AU-PR and AU-ROC, not AUPRO.
- The published PatchCore image AUROC spans 90.3–94.3 depending on setup.
- Any stage-4 comparison therefore names the backbone, resolution, crop and coreset differences alongside the numbers.
- The comparison table also carries, for the project's own numbers, both the 12-category and the 10-untouched-category means.

**Rules (plan):**
- Published numbers are **context, not a competition.** They come from different implementations, resolutions, preprocessing (center crops, image sizes) and sometimes metrics.
- The VisA 1-class split is the same one used here, but differences in resizing (here: 256×256 bilinear with no crop) can shift the results.
- In the comparison table, each published row lists its source, backbone, input size and whether it is a re-implementation.
- No statement "better/worse than published" is made unless the differences in the protocols are named alongside.
- The project's own PatchCore R18 is not compared against published WRN50 numbers as if the setups were equivalent.

## 9. Limitations and academic disclosure (to appear in the stage-4 report)

1. **Historical test exposure:** pcb3 and pipe_fryum (§7).
2. **Single method:** by amendment 3 and the approved scope statement D-01, stage 4 evaluates one method. No claim of superiority over CAE, PaDiM or any other method is made. Published results appear only as context, with the protocol differences stated.
3. **Single seed:** the intervals omit training randomness (review F-07).
4. **Proxy-only selection evidence:** the configuration was fixed by the user's directive. It was validated, not selected, on synthetic defects, whose limits are recorded (capsules foreground; shadows and holes).
5. **Thresholds from 45–90 normals:** threshold metrics are unstable (review F-09).
6. **AUPRO at 256 px:** slightly below a full-resolution reference; differences below about 0.01 are not interpreted.
7. **Latency is model-side only,** on one RTX 3050 laptop GPU.
8. **Deviations:** any memory-failure deviation or option-B refit is listed.

## 10. Approval checklist (to complete before stage 4)

- [x] Stage-4 scope approved: PatchCore ResNet18 only, no comparison claims (D-01, 2026-12-20).
- [ ] The user approves stage 4 explicitly, in writing.
- [x] Option A chosen and amendment 4 applied (2026-12-20; protocol `ca80b34f…`).
- [x] The set of configurations is final: the frozen baseline only, with E1 deferred (amendment 4).
- [x] The test suite passes on the code to be used: 73 passed on code `73e954f5…`. Future runs exclude the dataset tests (DEV-01).
- [x] The Option A code change is approved and fingerprinted (`73e954f5…`). `run.py` already keeps the maps (as float32). A dedicated stage-4 driver and the warning fix are not needed for Option A; the warning fix stays optional.
- [ ] The preflight passes, with free commit ≥ 5,000 MB.
- [ ] The pre-registration snapshot is written.
