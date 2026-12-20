# Handoff: VisA anomaly detection, PatchCore ResNet18. Updated 2026-12-20 ~13:50 IST

**State in one line:** stage 3 (proxy validation) is **complete**: 12 fits, one per category, under amendment 3. Its read-only audit is also complete. **Update 2026-12-20:** stage 4 was approved, executed once and frozen (`reports/STAGE4_RUN_RECORD.md`). **Stage 5 was approved and is complete:** see `reports/FINAL_REPORT.md`. **The project's staged plan is finished.**

All stage-3 numbers are **PROXY VALIDATION** (synthetic defects on held-out normal training images). They are **not** official VisA test results and say nothing about real industrial defects.

## 1. Current status

| Item | Status | Evidence |
|---|---|---|
| Binding protocol | **Amendment 4** (applied 2026-12-20 14:32): stage 4 scores the 12 frozen stage-3 models (Option A); E1 deferred; D-01 binding. Stage 3 itself ran under amendment 3 (`0de167d3…`) | `protocol/protocol.json`, SHA-256 `ca80b34f799dc635b7b319362ffa3cd82dab1da6102f53d4db3003dadc0415b0`; `protocol/AMENDMENT_4.md` |
| Stage-3 preflight | PASS at 2026-12-20 12:34:52 | `results_validation/preflight_report.md`, `preflight.json` |
| Stage-3 run | Complete, 12/12 categories, no failures, 12:35:41–13:05:00 | `results_validation/patchcore_r18/p3_r0.1/<category>/`, `results_validation/system_trace.csv` |
| Stage-3 selection | `p3_r0.1_nn`, the **only** candidate (a confirmation, not a comparison): mean proxy S = 0.9331, 95% CI [0.9263, 0.9402] | `results_validation/selection.json`, `selection.md` |
| Stage-3 audit | Complete, image-level and read-only | `results_validation/audit_stage3/STAGE3_AUDIT_REPORT.md` and companions; checksums in `audit_manifest.json` |
| Stage-4 scope | **Approved 2026-12-20:** PatchCore ResNet18 only, with no method-comparison claims; made binding by amendment 4 | `reports/DECISION_STAGE4_SCOPE.md` (decision D-01) |
| Stage-4 method | **Approved 2026-12-20:** Option A (score the frozen stage-3 checkpoints, no refit) and the config change; E1 deferred | `protocol/AMENDMENT_4.md`; `reports/FINAL_STAGE4_DECISION_BRIEF.md` |
| Stage 4 (official test) | **Executed once and frozen (2026-12-20, approved)**: Option A, 12/12 frozen checkpoints loaded, no refit, exit 0. Point means: image AUROC 0.918 (12 categories) and 0.908 (10 untouched); AUPRO 0.881 and 0.877. Deviation DEV-02 (equivalence tolerance, negligible) | `results_final/` (read-only; `manifest.sha256`), `reports/STAGE4_RUN_RECORD.md`, `reports/DEVIATION_LOG.md` |
| Stage 5 (bootstrap analysis and final report) | **Complete (2026-12-20, approved).**

**Results:**
- image AUROC 0.918 [0.906, 0.929] (12 categories) and 0.908 [0.895, 0.922] (10 untouched);
- AUPRO 0.881 [0.870, 0.893] and 0.877 [0.864, 0.889];
- both primary results are robust;
- full-resolution AUPRO 0.879.

**Code:** `643257de…` (adds `src/final_analysis.py`); 72 tests passed | `results_final_analysis/` (read-only; `manifest.sha256` `29d4b200…`), `reports/FINAL_REPORT.md` |

## 2. Frozen stage-3 configuration (amendment 3)

| Parameter | Value |
|---|---|
| Method | PatchCore, ResNet18 backbone (ImageNet, frozen), layers `layer2` and `layer3` (384 dims) |
| Neighbourhood pooling | 3×3 average pooling, stride 1 (`p3`) |
| Coreset | greedy, ratio 0.1, 128-dim projection, `n_start` 10, seed 0 |
| Image score | `nn`: maximum patch nearest-neighbour distance |
| Anomaly map | bilinear upsampling to 256×256, Gaussian blur σ = 4 |
| Other settings | batch 8, NN chunk 64 MB, input 256×256 (Pillow bilinear, no crop) |
| Data | fitted on 90% of each category's official training normals (seed 0); proxy = the other 10% plus 2 synthetic defects each (generator v3, seed 0): 864 normals and 1,728 defects in total |
| Fits | 12 (one per category); 12 proxy evaluations; B = 2000 paired image-level bootstrap |

## 3. Hashes, versions and preserved artifacts

| Item | Value |
|---|---|
| Binding protocol (amendment 4) | `protocol/protocol.json` `ca80b34f799dc635b7b319362ffa3cd82dab1da6102f53d4db3003dadc0415b0` |
| After amendment 3 (stage 3 ran under this version) | `protocol/protocol_v4_amendment3_2026-12-20.json` `0de167d3790c400a7040d3243e562520d5e8fbae58ea05d5a6e3619b82ddba45` |
| Frozen stage-4 checkpoints | `protocol/stage4_frozen_checkpoints.sha256` (12 files, equal to the audit's hashes), manifest SHA-256 `2bc4dc5b35a0211b8799c428096bfd790684966ef2561a971a082488ca882aa2` |
| Original frozen protocol | `protocol/protocol_v1_frozen_2026-12-20.json` `579ad79652dc3ad9fb5157d6fa0902aa814195e9b755cd5e8c082a3d649ce622` |
| After amendment 1 | `protocol/protocol_v2_amendment1_2026-12-20.json` `cbdd99f6d3b925e012f24aa41dc0b22e7a345487fbb080f91cc1b1ebf3bf7276` |
| After amendment 2 | `protocol/protocol_v3_amendment2_2026-12-20.json` `339f360a198ea1fd2f2e10729c9bc8485c6944afd713bebbf9036570aa36fb97` |
| Code fingerprint used by stage 3 (run.py + src/**/*.py, 23 files) | `e9f4302cee8de4fb93b92970dddd976e8cdafa0cef9b3ab60fe7d9230b503780`. It is recorded in every stage-3 record and was verified by the audit; snapshot `code_snapshots/stage3_code_e9f4302c.zip`. |
| Current code fingerprint (amendment 4 config keys) | `73e954f58d5d859617170f9e6327250278bc962fbc66168d34a9524caec9d85b`; snapshot `code_snapshots/stage4_code_amendment4.zip`; 73 tests passed (`code_snapshots/test_runs/`) |
| Stage-3 checkpoints | `checkpoints/validation/patchcore_r18/p3_r0.1/<category>.pt`, 12 files, 1,169.5 MB; SHA-256 values in `results_validation/audit_stage3/provenance_audit.md` |
| Stage-3 results | `results_validation/patchcore_r18/p3_r0.1/<category>/`: `validation_inference.json`, `proxy_metrics.json`, `proxy_scores.npz`, `proxy_bootstrap.npz`, `log.txt` |
| Proxy sets | `cache/proxy_256/<category>/` (generator v3); content hashes equal those recorded at scoring time |
| Environment | `D:\venvs\visa-patchcore` (Python 3.13.5, torch 2.11.0+cu128, CUDA 12.8, cuDNN 91900, NumPy 2.5.5), RTX 3050 6 GB laptop GPU |
| Trial artifacts (pre-protocol) | 40 of the 46 manifest files are in place and unchanged. The other 6 (CAE, PaDiM and PatchCore-WRN50 checkpoints of pcb3 and pipe_fryum) were **moved** to `D:\Industrial-Anomaly-Detection-Archive\checkpoints\` at 11:58 and remain byte-identical to `session_2026-12-20/review_resumed/manifest_before.sha256` (also recorded in `manifest_archived_checkpoints.sha256`). |

**Preserve; do not modify or delete:**
- all five protocol versions with their `.sha256` files, `stage4_frozen_checkpoints.sha256`, and `AMENDMENT_1/2/3/4.md`;
- `code_snapshots/`;
- `results/` and the trial checkpoints (in place and archived);
- `checkpoints/validation/` and `results_validation/`, including `audit_stage3/`;
- `cache/proxy_256/`, the stage-3 evaluation data (synthetic-defect proxy sets).

**Note (updated 2026-12-20 evening):** the decoded image caches `cache/visa_256/` (stage 4, includes test images) and `cache/train_only/` (stage 3) **were deleted with the user's approval** to free space. Both are derived from `VisA/` and can be rebuilt for all 12 categories:
- `python run.py --prepare <category>` rebuilds `cache/visa_256/`; check with `sha256sum -c results_final/cache_visa_256.sha256`.
- `python run_validation.py --prepare <category>` rebuilds `cache/train_only/`; check with `sha256sum -c reports/cache_train_only_deleted.sha256`.

The rebuild has not been run; with the same library versions it should reproduce the recorded hashes. Stage 5 needs `cache/visa_256/` (test masks) if it is ever rerun. Details: `reports/CLEANUP_MANIFEST.md`.

## 4. Stage-3 proxy results (from the audit; proxy validation only)

- **Unweighted mean of the 12 categories:**
  - image AUROC 0.9202 [0.9102, 0.9302];
  - image AP 0.9614;
  - pixel AUROC 0.9892;
  - pixel AP 0.4159;
  - AUPRO 0.9459 [0.9399, 0.9520];
  - S 0.9331 [0.9263, 0.9402].
- **Strongest categories:** candle (S 0.994), chewinggum (0.993) and pipe_fryum (0.992).
- **Weakest categories:** capsules (image AUROC 0.70, S 0.75), pcb2 (0.82), pcb3 (0.84), pcb4 (0.89) and pcb1 (0.89). In these, normal and synthetic-defect scores overlap strongly: d′ is 0.8–1.5, against 2.2–4.2 elsewhere.
- **Spot defects** (the lowest-contrast synthetic type) are missed most: AUROC 0.50 in capsules and 0.64–0.77 in pcb1–4. Score rises with defect visibility (Spearman ρ 0.62–0.85).
- **Pixel AUROC is high while pixel AP is moderate,** because defect pixels are only 0.14–0.20% of all pixels.
- **Resources:**
  - fit 38–196 s per category;
  - latency 13–28 ms per image at batch 1, model-side only;
  - GPU reserved ≤ 380 MB;
  - process commit ≤ 2.78 GB;
  - lowest free system commit during the run 1,461 MB, with no failure.

## 5. Known limitations and disclosures

- **Proxy, not test:** synthetic defects are a selection aid, not real validation data.
- **Proxy caveats** (recorded in the protocol):
  - the capsules foreground estimate is unreliable (6/54 held-out images fall back to whole-image placement);
  - in fryum, macaroni2 and pcb3 some defects land on shadow or background pixels.
- **No anomaly maps were retained.** The metric step deletes them by design, so pixel-level error localisation is not possible without new, approved inference.
- **No classification threshold was retained,** so threshold-based error counts cannot be reported. The audit uses rank-based error analysis instead.
- **NumPy "not writable" warning** during scoring: harmless in this read-only path. A fix is proposed but not applied (`results_validation/audit_stage3/warning_investigation.md`).
- **Historical test-data exposure:** the pre-protocol **trial** evaluated baseline methods on the **official test sets of pcb3 and pipe_fryum** (results in `results/`).
  - Those results are a separate result set and are never combined with stage-3 proxy results.
  - The project's full history is **not** test-data isolated.
  - Any stage-4 report must disclose this and report the 10 untouched categories separately, as the protocol requires.
- **Test suite:** 73 tests passed on 2026-12-20 at about 14:28, on the amendment-4 code (`code_snapshots/test_runs/pytest_after_amendment4_config.txt`). No test run on the stage-3 code `e9f4302c…` itself is recorded; it differs only by the two config keys.
- **Deviation DEV-01:** that test run included `tests/test_data.py`.
  - It read the split CSV's test labels, checked that test files exist, read the pcb3 annotations and decoded 5 pipe_fryum test masks.
  - No model touched test data and no metric was computed.
  - Recorded in `reports/DEVIATION_LOG.md`. Before stage 4, run the tests with `-k "not official_split_counts and not paths_masks and not annotations_cover and not real_masks"`.

## 6. Next steps (none is approved yet)

1. **Decided:**
   - scope D-01;
   - Option A, with the config change and amendment 4 applied;
   - E1 deferred.

   **Still open:** approval to **execute** stage 4, following `reports/FINAL_STAGE4_DECISION_BRIEF.md` §7 steps 1 and 6–11 (steps 2–5 are done), and the stage-5 bootstrap script (new code, after stage 4).
2. **Test suite:** done (73 passed). Repeat runs before stage 4 must exclude the dataset tests (DEV-01).
3. **Any new experiment** needs a new protocol amendment and explicit approval, and must keep stage 3 as the frozen baseline.
4. **Stage 4** only after explicit approval, following `reports/STAGE4_EVALUATION_PLAN.md`.

## 7. Rules that still bind

- **Test data:** no use for training, validation, tuning or selection; no test-score inspection before stage 4.
- **Running jobs:** one GPU job at a time; `OPENBLAS_NUM_THREADS=1`; system commit, not VRAM, is the binding limit; do not increase the page file; never start a job below the safe commit level.
- **Memory failures:** never retried with identical settings.
- **Approvals:** no training, inference, code or protocol change, or package change without explicit approval.

---

## Appendix A: SUPERSEDED handoff of 2026-12-20 ~11:20 (historical record, kept verbatim)

> **Superseded.** The 72-fit amendment-2 plan below was never run. Amendment 3 (11:37) replaced it with the 12-fit PatchCore ResNet18 experiment of sections 1–4. Its paths (`.venv`), hashes (protocol `339f360a…`, code `888b0601…`) and "not started" statements describe the state at 11:20 only.

    # Handoff: VisA anomaly detection (CAE, PaDiM, PatchCore). Paused 2026-12-20 ~11:20 IST
    
    **State in one line:** stage 3 (proxy-validation search) is prepared but **not started**:
    - no stage-3 model has been fitted;
    - no stage-3 checkpoint exists;
    - no test data has been read in stage 3.
    
    The code fixes and protocol amendment 2 are applied, but **the test suite has not yet been run on them**.
    
    ## 1. Rules that still bind (from the user)
    
    - **Test data:** never used for stage-3 training, validation, tuning or selection. No test-score inspection. Stages 4 and 5 need the user's explicit approval.
    - **Preserved files:** keep the original frozen protocol and the 46 trial result files unchanged.
    - **Running jobs:**
      - GPU jobs run strictly one at a time, with no other torch process while one runs.
      - Use `OPENBLAS_NUM_THREADS=1` everywhere.
      - Monitor system commit, which is the binding limit on this Windows laptop, not VRAM.
      - Never start a job below the safe commit level.
      - A memory failure is recorded and never retried with identical settings; change the settings and record a deviation instead.
    - **Honest reporting:** report failures as they happened and keep provenance. Synthetic defects are a proxy, not real validation data.
    - **Where stage 3 ends:** stage 3 ends with a concise report covering:
      - image AUROC, pixel AUROC, AP and AUPRO (proxy);
      - inference time;
      - resource usage;
      - failures;
      - the selected configurations;
      - provenance.
    
      Then STOP.
    
    ## 2. Hashes and versions now
    
    | Item | Value |
    |---|---|
    | Binding protocol `protocol/protocol.json` (amendment 2) | `339f360a198ea1fd2f2e10729c9bc8485c6944afd713bebbf9036570aa36fb97` (also in `protocol/protocol.sha256`) |
    | Original frozen protocol, unchanged | `protocol/protocol_v1_frozen_2026-12-20.json`, `579ad79652dc3ad9fb5157d6fa0902aa814195e9b755cd5e8c082a3d649ce622` |
    | Amendment-1 version, unchanged | `protocol/protocol_v2_amendment1_2026-12-20.json`, `cbdd99f6d3b925e012f24aa41dc0b22e7a345487fbb080f91cc1b1ebf3bf7276` |
    | Code fingerprint (run.py + src/**/*.py, 23 files) | `888b0601f67b6278ef5341772d509dc55f1eba825e49be796f0c7c660b4e9151` (changes with any code edit) |
    | Synthetic-defect generator | v3 (unchanged); proxy sets in `cache/proxy_256/` (864 held-out normals, 1,728 synthetic defects) |
    | Seeds | 0 for the split and models, 0 for the proxy generator, 0 for the bootstrap |
    | Trial files | all 46 unchanged (`sha256sum -c session_2026-12-20/review_resumed/manifest_before.sha256` passed at pause) |
    | Environment | Python 3.13.5 `.venv`, PyTorch 2.11.0+cu128, RTX 3050 6 GB laptop GPU |
    
    ## 3. Stage-3 job list (amendment 2): 6 fits per category × 12 categories = 72 fits, 108 candidate evaluations
    
    | Family | Job | Candidates (variants) | Status |
    |---|---|---|---|
    | padim | baseline (R18, 100 dims) | baseline | pending, all 12 categories |
    | padim | wrn50_dims100 | wrn50_dims100 | pending |
    | patchcore_r18 | p3_r0.1 (baseline) | p3_r0.1_nn, p3_r0.1_reweighted | pending |
    | patchcore_r18 | p5_r0.1 | p5_r0.1_nn, p5_r0.1_reweighted | pending |
    | patchcore_wrn50 | p3_r0.1 (baseline) | p3_r0.1_nn, p3_r0.1_reweighted | pending |
    | cae | baseline | baseline (1 − SSIM map) | pending |
    
    - **Settings:** each configuration is `src/config.py` `METHODS[family]` plus the job's settings (`src/validation.py: job_config`).
    - **Completed jobs:** none. `checkpoints/validation/` does not exist yet.
    - **Estimate (from trial timings, not measured):** about 4.4 h and about 11.6 GB of checkpoints, against 71 GB of free disk.
    - **Dropped by amendment 2:** PaDiM dims200; PatchCore coreset 0.01; WRN50 p5. The reasons are in `protocol/AMENDMENT_2.md`.
    
    ## 4. What was done in this session (before the pause)
    
    1. **Stage-3 code review.** The review (4 reviewers and 4 verifiers) finished. There were 28 findings: 20 confirmed and 8 refuted.
       - Findings: `session_2026-12-20/stage3_review/reviewer_findings.md`.
       - Verdicts: `session_2026-12-20/stage3_review/verifier_verdicts.md`.
       - Checks: `session_2026-12-20/stage3_review/checks/`.
    2. **Amendment 2** applied, with its record in `protocol/AMENDMENT_2.md`:
       - reduced candidate grid;
       - per-step commit gate;
       - the capsules, shadow and hole proxy limitations recorded as caveats. The generator was not changed; a tested plane-fit background rule is noted as the future fix.
    3. **Code fixes for the confirmed findings:**
       - **`run_validation.py`** (rewritten):
         - forces `OPENBLAS_NUM_THREADS=1` before any import;
         - refuses to start without a passing preflight for the current protocol hash;
         - start gate: waits up to 20 min for ≥5000 MB of free commit;
         - per-step gate before every GPU and metric step: waits up to 20 min for the estimated peak + 1000 MB, otherwise writes `not_started.json` and stops (exit 2);
         - stops after any memory failure;
         - skips the jobs of a category whose prepare step failed;
         - reuses saved results only when the config and proxy hash match, and the map files exist;
         - checks the select step's exit code.
       - **`src/validation.py`:**
         - `proxy_sha256()`, recorded in `validation_inference.json` and checked in the metric step;
         - an environment-versions block.
       - **`src/selection.py`** (rewritten):
         - each family is selected on its own, so a missing CAE result no longer blocks the others;
         - it refuses results with mixed settings, protocol, generator or proxy;
         - the "diff vs baseline" value is now the exact difference;
         - `selection.json` is stamped with provenance;
         - stale selection files are removed first.
       - **`src/preflight.py`:**
         - chunked hashing;
         - checks that the preserved protocol versions are unchanged;
         - a process query that fails is reported as unknown;
         - an overall pass/fail verdict, with exit code 1 on failure;
         - `preflight_report.md` is now generated from `preflight.json`.
       - **`src/methods/padim.py`:**
         - per-layer channel selection before upsampling (bitwise identical; about 0.7 GB less for WRN50);
         - lazy allocation of the precision matrix;
         - the inversion slice clipped to its block.
       - **`tests/test_validation.py`:** updated for the reduced grid, plus new tests for the fixes above.
    4. **Scripts used:** saved in `session_2026-12-20/stage3_review/scripts/`.
    
    ## 5. Not done yet: resume in this order
    
    1. **Check the machine.** No other Python or torch process, GPU idle, and enough free commit:
    
       ```
       .venv\Scripts\python.exe -c "from src.monitor import system_memory, MB; print(system_memory()['commit_available']/MB)"
       ```
    
       At the pause, free commit was only about 1.8 GB of an 18.7 GB limit, because of the user's applications (VS Code, Chrome, Claude, Defender, WebView2). Stage 3 needs ≥5000 MB to start. Close applications, or raise the page-file maximum (currently manual, 1024–4096 MB); the latter is the user's decision.
    2. **Run the test suite** with nothing else running and at least about 3 GB of free commit:
    
       ```
       set OPENBLAS_NUM_THREADS=1
       .venv\Scripts\python.exe -m pytest -q tests
       ```
    
       63 tests passed before this session's edits; the new and changed tests in `tests/test_validation.py` have never been run. Fix only real failures.
    3. **Update `protocol/EVALUATION_PROTOCOL.md`** (the readable summary) for amendment 2. It still names hash cbdd99f6… and the old 12-fit grid (sections 6 and 9 and the header). `protocol.json` is the binding version and is already correct.
    4. **Rerun the preflight:**
    
       ```
       set OPENBLAS_NUM_THREADS=1
       .venv\Scripts\python.exe run_validation.py --preflight
       ```
    
       It must print `Verdict: PASS`. The dry-construct runs only with ≥3000 MB free. The existing `results_validation/preflight.json` and `preflight_report.md` are stale (amendment-1 protocol, wrong totals), and the driver refuses them by design.
    5. **Run stage 3.** Run it in the foreground or background, and nothing else on the GPU:
    
       ```
       set OPENBLAS_NUM_THREADS=1
       .venv\Scripts\python.exe -u run_validation.py
       ```
    
       - It runs every non-CAE job category by category, then CAE.
       - It writes `results_validation/<family>/<job>/<category>/`, with checkpoints in `checkpoints/validation/`.
       - The system trace goes to `results_validation/system_trace.csv`.
       - Rerunning the same command resumes; finished jobs are skipped.
       - Exit codes: 0 = done and selected; 1 = some failure (see `error.json` files); 2 = stopped by a gate or a memory failure (see `not_started.json` or `error.json`). Do not use `--retry-failed` for memory failures.
    6. **Write the stage-3 report.** Use `results_validation/selection.json` and `.md` and each `proxy_metrics.json`, which give image AUROC and AP, pixel AUROC and AP, AUPRO, S, CIs and latency. Take resources from the `fit`/`resources`/`metric_step` fields and `system_trace.csv`. Report:
       - per-family candidate comparisons and the selection;
       - failures and deviations;
       - provenance (protocol 339f360a…, code hash, generator v3, seeds);
       - the proxy caveats.
    
       Label everything as PROXY VALIDATION, not test results. Then stop and wait for the user's approval before stage 4.
    
    ## 6. Preserved, must not be modified
    
    - `results/` (trial), `checkpoints/{cae,padim,patchcore_r18,patchcore_wrn50}/` (trial), `cache/visa_256/`.
    - `protocol/protocol_v1_frozen_2026-12-20.json` and `protocol/protocol_v2_amendment1_2026-12-20.json` with their `.sha256` files, and `protocol/AMENDMENT_1.md`.
    - `cache/train_only/` and `cache/proxy_256/` (stage-3 inputs; rebuilt only if their fingerprints change).
    
    ## 7. Process state at pause
    
    - No project Python, training or monitoring process is running. The review workflow, its system monitor and the commit alert were all stopped.
    - GPU at 0 MiB, with no compute apps.
    - The only related process seen was `agy.exe` (Antigravity itself), which was left alone.
