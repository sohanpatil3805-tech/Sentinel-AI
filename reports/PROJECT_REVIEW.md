# Project review: VisA industrial anomaly detection (state of 2026-12-20, after stage 3)

**Scope:** a read-only review of the whole project as it stands after the stage-3 proxy validation and its audit.

**What was not done:** no model was trained, fitted, loaded or run; no test image, label or test metric was opened; no experimental artifact was modified.

**What was inspected:**
- the directory tree and its sizes;
- the four protocol versions and three amendment records;
- `results_validation/` (all 12 stage-3 records, the selection, the preflight, the system trace, the audit);
- checkpoint metadata (names, sizes, SHA-256, not contents);
- `requirements*.txt` against the installed packages (`pip list`, read-only);
- `src/`, `tests/`, `run*.py` (static reading only);
- session documents;
- the portable package;
- the archive;
- current system resources.

**Labels used below:**
- **Verified** means checked against files during this review.
- **Unverified** means it could not be checked within the authorization; the reason is given.
- **Recommendation** marks the reviewer's suggestions. None of them has been carried out.

**Severity scale:**
- **High:** can affect the academic credibility of conclusions, or reproducibility, if left unaddressed.
- **Medium:** weakens rigour or interpretability.
- **Low:** organisation or documentation hygiene.
- **Info:** recorded for completeness.

## 1. What is verified to be sound

| Area | Verified evidence |
|---|---|
| Protocol integrity | The binding `protocol/protocol.json` SHA-256 is `0de167d3…ddba45` and equals `protocol.sha256`. v1 `579ad796…`, v2 `cbdd99f6…` and v3 `339f360a…` all equal their `.sha256` files (`results_validation/audit_stage3/provenance_audit.md`). The amendments are dated and each says what changed and why. |
| Amendment timing | Amendment 3 files are dated 11:37, and the first stage-3 fit started at 12:35:41 (`validation_inference.json`). So the scope change preceded every stage-3 result. |
| Stage-3 completeness | All 12 categories have their records, checkpoints, score, metric and bootstrap files. There are no `error.json` or `not_started.json` files. |
| Stage-3 configuration and provenance | Every record carries the approved configuration and the code hash `e9f4302c…`. |
| Data isolation in stage 3 | Stage 3 read only `cache/train_only/` and `cache/proxy_256/`. The proxy content hashes equal those recorded at scoring time. A runtime guard checks that the held-out, fit and test paths are disjoint (`src/validation.py`). The 12:34 preflight passed. |
| Numerical reproducibility of records | Image AUROC and AP recomputed from the saved scores equal the recorded values. The first 200 bootstrap resamples re-derive exactly from the protocol seed. The selection's mean S and CI re-derive to 1e-12 (`audit_stage3/scripts/audit_results.json`). |
| Environment documentation | The installed `torch 2.11.0+cu128`, `torchvision 0.26.0+cu128`, `numpy 2.5.5`, `pillow 13.0.0`, `scipy 1.18.1`, `scikit-learn 1.10.0`, `matplotlib 3.11.2` and `pytest 9.2.0` exactly match `requirements.txt`. Versions are also recorded in every stage-3 record. |
| Trial artifacts | 40 of the 46 manifest files are in place and unchanged. The other 6 checkpoints are in `D:\Industrial-Anomaly-Detection-Archive\checkpoints\` and are byte-identical to the original manifest hashes (checked in this review). |
| Portable package | `portable_patchcore_pkg/src`, `run.py` and `run_validation.py` are identical to the project copies (`diff -r`). |
| Split file | `VisA/split_csv/1cls.csv` and `spot-diff/split_csv/1cls.csv` are byte-identical (`a48557e6…`). |

## 2. Findings

### F-01 (High): the project's original three-method comparison is no longer part of the final evaluation

- **Evidence (verified):**
  - The original goal and the frozen v1 protocol compare a CAE, PaDiM and PatchCore.
  - Amendment 3 set `final_test.configurations` to "PatchCore ResNet18 p3_r0.1 only" and removed every other family (`protocol/AMENDMENT_3.md` §3).
  - The only cross-method evidence is the pre-protocol **trial** on pcb3 and pipe_fryum, the two categories whose test sets it used.
- **Impact:** after stage 4 the project can report how well one method performs, but not that PatchCore is better than PaDiM or a CAE on VisA. The trial comparison covers 2 categories, used test data, and cannot carry that claim.
- **Recommended action:**
  - **Either** state the scope explicitly in every report ("an evaluation of PatchCore R18; comparisons only against published numbers, with stated differences in protocol");
  - **or**, before stage 4 and by a new approved amendment, re-introduce one fixed-setting baseline (for example PaDiM R18 at trial settings: about 15 min and about 2 GB of checkpoints for 12 categories, from the preflight's trial-based estimate (not measured)). That needs no tuning, so it adds no selection on proxy results.

- **Status update (2026-12-20):** resolved by documentation. The user approved the scope statement "PatchCore ResNet18 only" (decision D-01, `reports/DECISION_STAGE4_SCOPE.md`). No baseline is added, and the protocol is unchanged.

### F-02 (High): historical test-data exposure of pcb3 and pipe_fryum

- **Evidence (verified):** `protocol.json` `test_categories_already_seen = ["pipe_fryum", "pcb3"]`. The trial results are in `results/` (not opened in this review).
- **Impact:** test results for 2 of 12 categories were seen before the protocol was frozen. No stage-3 choice used them, because stage 3 had one candidate. The project history is therefore not fully test-isolated.
- **Recommended action:**
  - keep the protocol's rule of reporting every stage-4 result over all 12 categories **and** over the 10 untouched ones, with conclusions only where they agree;
  - disclose the exposure in every report;
  - never merge trial and stage-4 numbers (see `STAGE4_EVALUATION_PLAN.md`).

### F-03 (High): the project directory is not under version control

- **Evidence (verified):** `git rev-parse` fails at the project root. Only `spot-diff/` (a clone of amazon-science/spot-diff) is a repository.
- **Impact:**
  - The code fingerprint proves *which* code produced a result, but the exact code of an earlier fingerprint cannot be recovered. For example, trial-era code and the 11:19 state (`888b0601…`) exist only as copies in session transcripts.
  - Any future edit to `src/` permanently replaces the stage-3 code. The only copies are `portable_patchcore_pkg/` and its zip, and they would have to be preserved by hand.
- **Recommended action:** with approval, initialise a repository and commit the current tree. Exclude `VisA/`, `cache/`, `checkpoints/` and large outputs, and tag `stage3-e9f4302c`. Until then, treat `portable_patchcore_pkg.zip` as the frozen code snapshot and record its SHA-256.

### F-04 (Medium): the stage-3 "selection" is a confirmation, not a model selection

- **Evidence (verified):** `selection.md` says "the only candidate of this family (the protocol lists no alternative)".
- **Impact:** the pre-registered selection rule (paired CI above 0) was never exercised. Stage 3 provides proxy-validation **evidence** for one fixed configuration. It does not show that this configuration is preferable to alternatives on the proxy.
- **Recommended action:** call it "proxy validation of the fixed configuration" in reports. The audit already avoids claiming superiority.

### F-05 (Medium): the test suite was not shown to pass on the stage-3 code

- **Evidence:**
  - No `.pytest_cache`, pytest log or test report exists after the 11:19 code edits (verified).
  - `tests/test_validation.py` has been updated for amendment 3 (line 88 expects one PatchCore job, verified by static reading).
  - The preflight dry-construct passed at 12:34 (verified).
- **Unverified:** whether all 61 tests pass. Running them would fit small models on random tensors, which is outside this review's authorization.
- **Impact:** code changes made after the last recorded green run (63 passed before the 11:19 edits) have no recorded test evidence.
- **Recommended action:** with approval, run `pytest -q` once. It trains nothing on VisA. Archive its output with the code hash.

### F-06 (Medium): anomaly maps were not retained

- **Evidence (verified):** the metric step deletes `proxy_maps_*.npy` after computing the metrics (`src/validation.py`, `_evaluate`). The audit had to stay image-level.
- **Impact:**
  - pixel-level error localisation is impossible;
  - pixel metrics cannot be re-derived;
  - a reviewer cannot inspect what the model highlighted.
- **Recommended action:** in stage 4, and in any new experiment, keep the maps, compressed to float16 (about 35 MB per 270 images). Plan the disk accordingly (`STAGE4_EVALUATION_PLAN.md`). Changing the code needs approval.

### F-07 (Medium): uncertainty covers image sampling only

- **Evidence (verified, protocol):**
  - the bootstrap resamples images;
  - every model is a single seed-0 fit;
  - the protocol's optional 3-seed study was not run;
  - cuDNN is not deterministic.
- **Impact:** the reported intervals ignore fit-to-fit variability (coreset start points, projection) and so understate the total uncertainty. This matters most where categories differ only slightly.
- **Recommended action:** report this limitation. If approved, run the protocol's seed study for the final configuration only (about 30 min per seed for 12 categories: 22 min of fitting from the stage-3 fit times, plus scoring and metrics).

### F-08 (Medium): the synthetic-defect proxy has known validity limits

- **Evidence (verified):**
  - amendments 2 and 3 record the capsules foreground and shadow/hole caveats;
  - the audit shows spot defects at chance in capsules;
  - the proxy's agreement with real defects is unknown until stage 4.
- **Impact:** weak proxy results (capsules, PCBs) may partly reflect the synthetic defects rather than the method. Strong proxy results may not transfer to real defects.
- **Recommended action:**
  - report proxy-versus-test rank agreement after stage 4, as the protocol already plans;
  - do not tune on the proxy without a pre-registered amendment (see `NEXT_EXPERIMENT_PROPOSAL.md`).

### F-09 (Medium): thresholds will be estimated from very few normals

- **Evidence (verified, protocol and data):**
  - image and pixel thresholds are the 99th percentile of 45–90 held-out normal scores per category;
  - with linear interpolation, that sits between the two largest values for n = 45, and between the largest and second largest for n = 90.
- **Impact:** F1, precision and recall at these thresholds will be sensitive to one or two held-out images. Threshold-free metrics are unaffected.
- **Recommended action:** report the threshold metrics as secondary, as the protocol does. Add a sensitivity note, and do not recalibrate on test data. A threshold-uncertainty analysis is included in `STAGE4_EVALUATION_PLAN.md`.

### F-10 (Medium): free system commit is marginal for unattended runs

- **Evidence (verified):**
  - free commit fell to 1,461 MB at 13:01:20 during the pcb4 GPU step (`results_validation/system_trace.csv`);
  - at review time, 4,830 MB of a 17,101 MB limit was free, which is below the protocol's 5,000 MB start gate;
  - the per-step gate checks only at step start.
- **Impact:**
  - the stage-4 start gate may refuse to run unless other applications are closed;
  - a mid-step dip can still cause a memory failure.
- **Recommended action:**
  - close heavy applications before approved runs;
  - keep the gate;
  - do **not** change the page file (the user's instruction).

### F-11 (Low): undocumented removal of the trial image cache

- **Evidence (verified):** `cache/visa_256/` no longer exists. The `cache/` folder mtime is 11:55, and no document records the removal (handoff corrected in this session).
- **Impact:** the cache is derived and can be rebuilt from `VisA/` (`src/data.py`, `CACHE_VERSION`), so no data is lost. It contained decoded test images, so rebuilding it must happen only within an approved stage 4.
- **Recommended action:** record the removal in the session log. Rebuild only under stage-4 approval.

### F-12 (Low): trial checkpoints were relocated, and the preflight was changed to accept the archive

- **Evidence (verified):**
  - 6 trial checkpoints were moved to the archive at 11:58;
  - `src/preflight.py` now reads `manifest_archived_checkpoints.sha256` and accepts archived copies with matching hashes;
  - the archived copies match the original hashes.
- **Impact:** integrity holds, but the relocation is recorded only in a manifest file and in the corrected handoff.
- **Recommended action:** keep the archive and both manifests together, and mention them in any final report.

### F-13 (Low): stale or contradictory documents

- **Evidence (verified):**
  - `session_2026-12-20/STATUS.md` (10:17) predates amendments 2 and 3;
  - `HANDOFF_ANTIGRAVITY.md` described the never-run 72-fit plan as current, until it was corrected in this session;
  - the stage-3 review documents in `session_2026-12-20/stage3_review/` refer to the 144- and 72-fit grids.
- **Impact:** readers may take a superseded plan as the plan that was executed.
- **Recommended action:**
  - treat `HANDOFF_ANTIGRAVITY.md` (corrected), the protocol and `results_validation/audit_stage3/` as authoritative;
  - add a one-line "superseded" banner to `STATUS.md` when edits are next authorized (not done here, as it is outside this task's write scope).

### F-14 (Low): the code fingerprint does not cover `run_validation.py` or `tests/`

- **Evidence (verified):** `src/provenance.py` hashes `run.py` and `src/**/*.py` only.
- **Impact:** changes to the stage-3 driver, which contains the commit gates and the step order, are not reflected in the recorded hash.
- **Recommended action:** in the next approved code revision, include `run_validation.py` and record the test-suite hash separately.

### F-15 (Low): duplicated and unnecessary items in the project root

- **Evidence (verified):**
  - `portable_patchcore_pkg/` and its zip duplicate `src/` (currently identical);
  - `spot-diff/` is a clone of the upstream VisA repository, including `.git` and a `.DS_Store`, and its split CSV duplicates `VisA/split_csv/1cls.csv`;
  - there is a root-level `__pycache__/`;
  - `session_2026-12-20/` holds 59 MB of review transcripts and checks;
  - there is no top-level README.
- **Impact:** copies of the code can drift apart, and a new reader has no entry point.
- **Recommended action:** add a short top-level README pointing to the protocol, the handoff, `results_validation/audit_stage3/` and `reports/`. Keep `portable_patchcore_pkg.zip` as the code snapshot (see F-03). Nothing was deleted.

### F-16 (Low): ambiguous name "P3"

- **Evidence (verified):** the user's directive quoted in `AMENDMENT_3.md` says "Feature layer: P3". The implemented `p3` means 3×3 neighbourhood pooling over layers 2 and 3, and the amendment explains this.
- **Impact:** a reader could take "P3" to mean a feature-pyramid level or layer 3.
- **Recommended action:** in reports, write "layers 2+3, 3×3 neighbourhood (`p3`)".

### F-17 (Low): the NumPy "not writable" warning in every stage-3 log

- **Evidence (verified):** this was investigated statically in `audit_stage3/warning_investigation.md`. It is harmless: `.to("cuda")` copies the data and nothing writes to the input.
- **Recommended action:** apply the proposed batch-copy fix in the next approved code revision.

### F-18 (Info): latency figures are model-side only

- **Evidence (verified):** the latency covers host-to-device copy, the model, the NN search, the map and the copy back, at batch 1 on pre-decoded images.
- **Recommended action:** if deployment claims are made, measure end-to-end latency (decoding, resizing, application) in an approved benchmark.

### F-19 (Info): the AUPRO approximation at 256 px

- **Evidence (verified, earlier review, documented in `protocol/EVALUATION_PROTOCOL.md` §4):** 256-px AUPRO is 0.004–0.032 below a full-resolution reference on the trial categories. Differences below about 0.01 are not interpreted.
- **Recommended action:** keep the full-resolution reference AUPRO column planned for stage 5.

### F-20 (Info): one unexplained slow fit

- **Evidence (verified):** pcb2's coreset took 193 s, against 145–156 s for the other categories with 810–815 training images.
- **Impact:** none on the results. The cause is unrecorded (possibly CPU or GPU contention).

## 3. Summary table

| ID | Severity | Topic | Action requires approval? |
|---|---|---|---|
| F-01 | High | final evaluation no longer compares methods | **resolved:** scope statement D-01 approved |
| F-02 | High | historical pcb3/pipe_fryum test exposure | no (disclosure); already in the protocol |
| F-03 | High | no version control | yes |
| F-04 | Medium | single-candidate "selection" | no (wording) |
| F-05 | Medium | test suite not shown to pass on the stage-3 code | yes (it runs unit tests) |
| F-06 | Medium | anomaly maps deleted | yes (code change for future runs) |
| F-07 | Medium | no training-seed uncertainty | yes (seed study) |
| F-08 | Medium | proxy validity limits | no (reporting) |
| F-09 | Medium | thresholds from 45–90 normals | no (reporting) |
| F-10 | Medium | marginal system commit | no (operational) |
| F-11 | Low | trial cache removed, undocumented | no |
| F-12 | Low | checkpoints relocated to the archive | no |
| F-13 | Low | stale documents | edit approval for STATUS.md |
| F-14 | Low | fingerprint excludes the driver and tests | yes (code) |
| F-15 | Low | duplication, no README | yes (file changes) |
| F-16 | Low | "P3" naming | no |
| F-17 | Low | NumPy warning | yes (code) |
| F-18 | Info | latency scope | — |
| F-19 | Info | AUPRO approximation | — |
| F-20 | Info | slow pcb2 fit | — |

## 4. Storage and resources (verified at review time)

| Item | Size |
|---|---|
| `VisA/` | 1.9 GB |
| `cache/` (`train_only` 1.6 GB, `proxy_256` 0.6 GB) | 2.3 GB |
| `checkpoints/` (trial R18 PatchCore and 12 stage-3) | 1.4 GB |
| `results/` (trial) | 445 MB |
| `results_validation/` (including the audit) | 29 MB |
| `session_2026-12-20/` | 59 MB |
| Archive (6 trial checkpoints) | 1.1 GB |
| Free disk on D: | 71 GB |
| System commit | 4,830 MB free of a 17,101 MB limit; RAM 7.3 GB available of 16.1 GB |
| GPU | RTX 3050 6 GB, 0 MiB in use, driver 621.40 |
