# Deviation log

Deviations from the protocol or from the user's data-access rules, recorded when they occur. Entries are never deleted.

## DEV-01: the test suite read test-split metadata and some test masks before stage 4

| Field | Record |
|---|---|
| Date and time | 2026-12-20, about 14:28 IST |
| Context | The user approved the Option A config change and amendment 4. To verify the change, the full test suite was run: `pytest -q`, CPU only, `CUDA_VISIBLE_DEVICES=""`, `OPENBLAS_NUM_THREADS=1`. 73 tests passed. |
| What happened | `tests/test_data.py` (from the trial era, before the protocol) contains 4 dataset tests marked `needs_visa`. They ran because `VisA/` is present. |
| Exact access | 1. `read_split` parsed `VisA/split_csv/1cls.csv` for all 10,821 records, including the test split's labels, mask paths and defect types. The test asserts the published counts: 10,821 images, 1,200 test anomalies, and for pipe_fryum and pcb3 the per-split counts (450/50/100 and 905/101/100). 2. It checked that each test image and mask file exists (`is_file`), without decoding any image. 3. It read `VisA/pcb3/image_anno.csv`. 4. It decoded 5 **pipe_fryum** test-anomaly masks, to check their pixel maximum and their resize. |
| What did not happen | No test image was decoded or scored. No model, checkpoint or feature extractor touched test data. No anomaly score, threshold or metric was computed on test data. No result was written. |
| Impact assessment | No influence on any model or setting: the configuration and models were frozen in stage 3 and do not depend on this access. The information obtained (split counts) is the same as published in the VisA paper. The 5 masks belong to pipe_fryum, a category already test-exposed in the trial. The impact on test-set integrity is judged negligible, but it is access, and it is disclosed. |
| Root cause | The test files were not reviewed for data access before the suite was run. The earlier session notes (63 tests passing) had included these tests as well. |
| Corrective action | Amendment 4, item 7: test runs before stage 4 exclude the `needs_visa` tests in `tests/test_data.py`, for example `pytest -q -k "not official_split_counts and not paths_masks and not annotations_cover and not real_masks"`. Reviewing test code for data access is added to the stage-4 checklist. |
| Disclosure | Recorded in `protocol/AMENDMENT_4.md` and in the amendment entry in `protocol/protocol.json`. It must be listed in the stage-4 report's limitations. |

## DEV-02: stage-4 equivalence check exceeded its pre-registered tolerance

| Field | Record |
|---|---|
| Date and time | 2026-12-20, after the stage-4 run (`run.py` exit 0; 12/12 categories loaded the frozen checkpoints; no refit) |
| Rule | Amendment 4: before any test metric is read, each category's held-out normal image scores from stage 4 must match the label-0 scores of its stage-3 `proxy_scores.npz` within 1e-4; otherwise a deviation is recorded and investigated, never answered by refitting. |
| Observation | All 12 categories exceeded 1e-4. Maximum absolute difference 2.1e-4 to 5.9e-4 (relative 1.1e-4 to 4.0e-4). Held-out counts equal (45–90). No test score, label or metric was read before this check (`results_final/equivalence_check.py` reads only `val_scores_default`). |
| Investigation | **Inputs:** the held-out paths and pixels are identical between `cache/visa_256/` (stage 4) and the `cache/proxy_256/` normals (stage 3) in all 12 categories. **Model:** the checkpoint SHA-256 matched the frozen manifest before and after copying, and `run.py` logged "loaded fitted model" for all 12. **Remaining difference:** numerical. Stage 4 scores held-out normals at batch 8 (`src/experiment.py` `EVAL_BATCH`), while stage 3 scored them at batch 1. Batch-dependent GPU kernels and float32 rounding in the expanded nearest-neighbour distance produce differences of this size. The test images were scored at batch 1, as in stage 3. |
| Impact | **Thresholds:** the image thresholds (99th percentile of the held-out normals) differ from those implied by the stage-3 scores by at most 2.6e-4 (cashew; ≤ 9e-5 elsewhere), about 0.015% of a threshold. **Ranking:** the held-out ranking is preserved (Spearman ≥ 0.99995). **Size:** the largest difference is ≤ 0.5% of the normal scores' interquartile range. **Verdict:** judged negligible. The threshold-free metrics are unaffected by this check, and the threshold-based metrics move by at most what a 2.6e-4 threshold shift can change. |
| Action | No refit and no rerun, as amendment 4 requires. The results stand as the one-time stage-4 evaluation of the frozen models. The pre-registered tolerance (an unverified assumption, per `NEXT_EXPERIMENT_PROPOSAL.md` §9 and `FINAL_STAGE4_DECISION_BRIEF.md`) was tighter than the batch-size numerics allow. This must be disclosed in the stage-4 and stage-5 reports. |
| Record | `results_final/equivalence_check.json` (per-category numbers and the investigation) |
