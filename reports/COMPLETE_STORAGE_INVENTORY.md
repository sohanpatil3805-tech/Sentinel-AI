# Complete storage inventory

**Date:** 2026-12-20. **Inventory only:** nothing was deleted, moved, renamed or modified; this file is the only addition.
**Units:** MB = 1,048,576 bytes. Where a second figure is shown in parentheses, it is the real disk use (hard-linked files counted once).
**Paths** are relative to `D:\Industrial-Anomaly-Detection`; `ARCHIVE/` means `D:\Industrial-Anomaly-Detection-Archive`.

## Summary

| | Files | Apparent MB | On disk MB |
|---|---|---|---|
| Project | 14,042 | 5,475.5 | 4,306.2 |
| Archive | 7 | 1,089.6 | 1,089.6 |

- **`checkpoints/final/` costs nothing.** Its 12 files are hard links to `checkpoints/validation/`. Deleting it would free **0 bytes**.
- **Little is left that is safe to delete:** category A recovers 0.3 MB.
- **The larger options all have a cost:** the archive (1,089.6 MB, the only copy of the trial models), the trial R18 models (183.0 MB) and review records.
- **Space could be saved without removing anything** with NTFS compression (rough estimate, up to ~546 MB) or, for the two duplicate maps, hard links (87.8 MB).
- **Older documents are out of date:** `reports/STORAGE_AUDIT.md`, `reports/CLEANUP_MANIFEST.md` and `HANDOFF_ANTIGRAVITY.md` still describe `final/` as separate copies and/or `cache/proxy_256/` as present.

## 1. Folder-by-folder breakdown (grouped; every folder individually in the appendix)

| Folder | MB | Files | Main types | Contents | Class |
|---|---|---|---|---|---|
| (project root) | 5,475.5 (4,306.2) | 14,042 | .pt, .jpg, .npy | project (top-level scripts, handoff, requirements, zip) | mixed |
| checkpoints | 2,521.6 (1,352.3) | 27 | .pt, .md | all model checkpoints | essential |
| checkpoints/validation/patchcore_r18/p3_r0.1 | 1,169.3 | 12 | .pt | 12 frozen stage-3 PatchCore R18 models (protocol paths) | essential |
| checkpoints/final/patchcore_r18 | 1,169.3 | 12 | .pt | stage-4 names: NTFS hard links to validation/ (no extra disk) | essential (no cost) |
| checkpoints/patchcore_r18 | 183.0 | 2 | .pt | trial R18 models pcb3, pipe_fryum (bank tensors equal stage-3) | historical; tensor-duplicate |
| VisA | 1,831.6 | 12,037 | .jpg, .png, .csv | official VisA dataset (images, masks, annotations, splits) | essential |
| VisA/split_csv | 1.9 | 3 | .csv | official VisA dataset (images, masks, annotations, splits) | essential |
| VisA/candle/ (with Data/) | 122.4 | 1,201 | .jpg, .png, .csv | normal 1000 files 111.2 MB; anomaly 100 files 10.9 MB; masks 100 files 0.2 MB | essential |
| VisA/capsules/ (with Data/) | 164.0 | 803 | .jpg, .png, .csv | normal 602 files 140.1 MB; anomaly 100 files 23.7 MB; masks 100 files 0.2 MB | essential |
| VisA/cashew/ (with Data/) | 175.0 | 701 | .jpg, .png, .csv | normal 500 files 142.8 MB; anomaly 100 files 31.9 MB; masks 100 files 0.2 MB | essential |
| VisA/chewinggum/ (with Data/) | 80.3 | 704 | .jpg, .png, .csv | normal 503 files 66.5 MB; anomaly 100 files 13.5 MB; masks 100 files 0.2 MB | essential |
| VisA/fryum/ (with Data/) | 80.8 | 701 | .jpg, .png, .csv | normal 500 files 66.8 MB; anomaly 100 files 13.6 MB; masks 100 files 0.3 MB | essential |
| VisA/macaroni1/ (with Data/) | 122.1 | 1,201 | .jpg, .png, .csv | normal 1000 files 110.1 MB; anomaly 100 files 11.8 MB; masks 100 files 0.2 MB | essential |
| VisA/macaroni2/ (with Data/) | 115.7 | 1,201 | .jpg, .png, .csv | normal 1000 files 105.0 MB; anomaly 100 files 10.5 MB; masks 100 files 0.2 MB | essential |
| VisA/pcb1/ (with Data/) | 283.2 | 1,205 | .jpg, .png, .csv | normal 1004 files 258.1 MB; anomaly 100 files 24.8 MB; masks 100 files 0.2 MB | essential |
| VisA/pcb2/ (with Data/) | 261.2 | 1,202 | .jpg, .png, .csv | normal 1001 files 236.0 MB; anomaly 100 files 24.9 MB; masks 100 files 0.2 MB | essential |
| VisA/pcb3/ (with Data/) | 147.2 | 1,207 | .jpg, .png, .csv | normal 1006 files 133.6 MB; anomaly 100 files 13.4 MB; masks 100 files 0.2 MB | essential |
| VisA/pcb4/ (with Data/) | 224.3 | 1,206 | .jpg, .png, .csv | normal 1005 files 202.3 MB; anomaly 100 files 21.7 MB; masks 100 files 0.3 MB | essential |
| VisA/pipe_fryum/ (with Data/) | 53.5 | 701 | .jpg, .png, .csv | normal 500 files 44.0 MB; anomaly 100 files 9.2 MB; masks 100 files 0.2 MB | essential |
| cache | <0.1 | 2 | .sha256, .md | rebuild notes and hash list of deleted caches | essential (tiny) |
| results_final | 552.7 | 95 | .npy, .png, .npz | stage-4 official-test outputs: maps, scores, metrics, logs (read-only) | essential |
| results_final/patchcore_r18/ (12 category folders) | 541.3 | 60 | .npy, .npz, .json | stage-4 official-test outputs: maps, scores, metrics, logs (read-only) | essential |
| results_final/figures | 11.3 | 12 | .png | stage-4 official-test outputs: maps, scores, metrics, logs (read-only) | essential |
| results_final/logs | <0.1 | 13 | .txt | stage-4 official-test outputs: maps, scores, metrics, logs (read-only) | essential |
| results_final_analysis | 1.4 | 19 | .npz, .json, .csv | stage-5 bootstrap, intervals, tables, diagnostics (read-only) | essential |
| results_final_analysis/diagnostics | <0.1 | 1 | .txt | stage-5 bootstrap, intervals, tables, diagnostics (read-only) | essential |
| results | 444.5 | 57 | .npy, .png, .npz | pre-protocol trial results (pcb3, pipe_fryum) | historical evidence |
| results/cae | 177.5 | 13 | .npy, .npz, .json | pre-protocol trial results (pcb3, pipe_fryum) | historical evidence |
| results/padim | 87.9 | 11 | .npy, .npz, .json | pre-protocol trial results (pcb3, pipe_fryum) | historical evidence |
| results/patchcore_r18 | 87.9 | 11 | .npy, .npz, .json | pre-protocol trial results (pcb3, pipe_fryum) | historical evidence |
| results/patchcore_wrn50 | 87.9 | 11 | .npy, .npz, .json | pre-protocol trial results (pcb3, pipe_fryum) | historical evidence |
| results/figures | 3.2 | 2 | .png | pre-protocol trial results (pcb3, pipe_fryum) | historical evidence |
| results/logs | 0.1 | 5 | .csv, .txt | pre-protocol trial results (pcb3, pipe_fryum) | historical evidence |
| results_validation | 28.1 | 133 | .png, .npz, .json | stage-3 proxy-validation results and selection | essential |
| results_validation/patchcore_r18/ (12 category folders) | 1.2 | 60 | .npz, .json, .txt | stage-3 proxy-validation results and selection | essential |
| results_validation/audit_stage3 | 26.8 | 55 | .png, .json, .md | stage-3 audit report, figures, scripts | essential (audit record) |
| results_validation/audit_stage3/category_visualizations | 26.4 | 46 | .png | stage-3 audit report, figures, scripts | essential (audit record) |
| results_validation/audit_stage3/scripts | 0.3 | 3 | .json, .py | stage-3 audit report, figures, scripts | essential (audit record) |
| results_validation/logs | <0.1 | 13 | .txt | stage-3 proxy-validation results and selection | essential |
| code_snapshots | 17.9 | 6 | .zip, .txt | code snapshots, test-run and stage-5 logs | essential |
| code_snapshots/test_runs | <0.1 | 2 | .txt | code snapshots, test-run and stage-5 logs | essential |
| code_snapshots/stage5_logs | <0.1 | 1 | .txt | code snapshots, test-run and stage-5 logs | essential |
| protocol | 6.0 | 25 | .png, .json, .md | protocol versions, amendments, checks, checkpoint hashes | essential |
| protocol/stage2_checks | 2.1 | 6 | .png, .py, .txt | protocol versions, amendments, checks, checkpoint hashes | essential |
| protocol/stage3_preflight | 3.8 | 3 | .png | protocol versions, amendments, checks, checkpoint hashes | essential |
| reports | 0.2 | 13 | .md, .patch, .sha256 | final report and all decision/audit/cleanup documents | essential |
| src | 0.2 | 23 | .py | source code | essential |
| src/methods | <0.1 | 4 | .py | source code | essential |
| tests | <0.1 | 11 | .py | unit tests | essential |
| portable_patchcore_pkg | 0.3 | 51 | .py, .json, .md | extracted copy of portable_patchcore_pkg.zip | duplicated (of the zip) |
| spot-diff | 6.7 | 46 | .pack, .png, .csv | upstream amazon-science/spot-diff clone (split CSVs, utils) | reproducible (re-clone) |
| spot-diff/.git | 2.5 | 32 | .pack, .sample, .idx | git data of the upstream VisA repo clone | reproducible (re-clone) |
| session_2026-12-20 | 64.3 | 1,489 | .npz, .npy, .png | session review records, transcripts, findings | historical evidence |
| session_2026-12-20/scripts | <0.1 | 8 | .py, .ps1 | session review records, transcripts, findings | historical evidence |
| session_2026-12-20/review_partial | 6.6 | 29 | .jsonl, .md, .py | session review records, transcripts, findings | historical evidence |
| session_2026-12-20/review_resumed | 0.6 | 65 | .txt, .py, .md | session review records, transcripts, findings | historical evidence |
| session_2026-12-20/scratch_preserved | 7.3 | 70 | .png, .py, .md | scripts and previews copied out of temp during cleanup | historical |
| session_2026-12-20/scratch_preserved/fg_eval_previews | 7.2 | 36 | .png | scripts and previews copied out of temp during cleanup | historical |
| session_2026-12-20/stage3_review | 49.7 | 1,316 | .npz, .npy, .png | session review records, transcripts, findings | historical evidence |
| …/checks/verify-validation_selection/ (405 folders) | 18.9 | 706 | .npz, .json, .py | stage-3 review check scripts and their synthetic test outputs | historical (review evidence) |
| …/checks/verify-isolation_proxy/ (11 folders) | 13.9 | 31 | .npy, .png, .npz | stage-3 review check scripts and their synthetic test outputs | historical (review evidence) |
| …/checks/validation_selection/ (321 folders) | 10.5 | 487 | .npz, .json, .py | stage-3 review check scripts and their synthetic test outputs | historical (review evidence) |
| …/checks/isolation_proxy/ (5 folders) | 6.0 | 31 | .png, .txt, .py | stage-3 review check scripts and their synthetic test outputs | historical (review evidence) |
| …/checks/methods/ (2 folders) | 0.1 | 21 | .py, .txt | stage-3 review check scripts and their synthetic test outputs | historical (review evidence) |
| …/checks/preflight_protocol/ (1 folders) | <0.1 | 15 | .py, .txt | stage-3 review check scripts and their synthetic test outputs | historical (review evidence) |
| …/checks/verify-methods/ (1 folders) | <0.1 | 10 | .py, .txt | stage-3 review check scripts and their synthetic test outputs | historical (review evidence) |
| …/checks/verify-preflight_protocol/ (1 folders) | <0.1 | 8 | .py, .txt | stage-3 review check scripts and their synthetic test outputs | historical (review evidence) |
| ARCHIVE | 1,089.6 | 7 | .pt, .sha256 | trial checkpoints moved out of the project (CAE, PaDiM, WRN50) | historical evidence (only copy) |
| ARCHIVE/checkpoints/patchcore_wrn50 | 732.0 | 2 | .pt | trial checkpoints moved out of the project (CAE, PaDiM, WRN50) | historical evidence (only copy) |
| ARCHIVE/checkpoints/padim | 315.6 | 2 | .pt | trial checkpoints moved out of the project (CAE, PaDiM, WRN50) | historical evidence (only copy) |
| ARCHIVE/checkpoints/cae | 42.0 | 2 | .pt | trial checkpoints moved out of the project (CAE, PaDiM, WRN50) | historical evidence (only copy) |

## 2. Largest 50 files (hard-linked names on one line)

| # | MB | File |
|---|---|---|
| 1 | 489.0 | ARCHIVE/checkpoints/patchcore_wrn50/pcb3.pt |
| 2 | 243.0 | ARCHIVE/checkpoints/patchcore_wrn50/pipe_fryum.pt |
| 3 | 157.8 | ARCHIVE/checkpoints/padim/pipe_fryum.pt |
| 4 | 157.8 | ARCHIVE/checkpoints/padim/pcb3.pt |
| 5 | 122.3 | checkpoints/validation/patchcore_r18/p3_r0.1/pcb3.pt  (+ hard link checkpoints/final/patchcore_r18/pcb3.pt) |
| 6 | 122.3 | checkpoints/patchcore_r18/pcb3.pt |
| 7 | 122.1 | checkpoints/validation/patchcore_r18/p3_r0.1/pcb1.pt  (+ hard link checkpoints/final/patchcore_r18/pcb1.pt) |
| 8 | 122.1 | checkpoints/validation/patchcore_r18/p3_r0.1/pcb4.pt  (+ hard link checkpoints/final/patchcore_r18/pcb4.pt) |
| 9 | 121.7 | checkpoints/validation/patchcore_r18/p3_r0.1/pcb2.pt  (+ hard link checkpoints/final/patchcore_r18/pcb2.pt) |
| 10 | 121.5 | checkpoints/validation/patchcore_r18/p3_r0.1/macaroni1.pt  (+ hard link checkpoints/final/patchcore_r18/macaroni1.pt) |
| 11 | 121.5 | checkpoints/validation/patchcore_r18/p3_r0.1/macaroni2.pt  (+ hard link checkpoints/final/patchcore_r18/macaroni2.pt) |
| 12 | 121.5 | checkpoints/validation/patchcore_r18/p3_r0.1/candle.pt  (+ hard link checkpoints/final/patchcore_r18/candle.pt) |
| 13 | 73.2 | checkpoints/validation/patchcore_r18/p3_r0.1/capsules.pt  (+ hard link checkpoints/final/patchcore_r18/capsules.pt) |
| 14 | 61.2 | checkpoints/validation/patchcore_r18/p3_r0.1/chewinggum.pt  (+ hard link checkpoints/final/patchcore_r18/chewinggum.pt) |
| 15 | 60.8 | checkpoints/validation/patchcore_r18/p3_r0.1/pipe_fryum.pt  (+ hard link checkpoints/final/patchcore_r18/pipe_fryum.pt) |
| 16 | 60.8 | checkpoints/validation/patchcore_r18/p3_r0.1/cashew.pt  (+ hard link checkpoints/final/patchcore_r18/cashew.pt) |
| 17 | 60.8 | checkpoints/validation/patchcore_r18/p3_r0.1/fryum.pt  (+ hard link checkpoints/final/patchcore_r18/fryum.pt) |
| 18 | 60.8 | checkpoints/patchcore_r18/pipe_fryum.pt |
| 19 | 50.3 | results/cae/pcb3/maps_l2.npy |
| 20 | 50.3 | results/cae/pcb3/maps_ssim.npy |
| 21 | 50.3 | results/padim/pcb3/maps_default.npy |
| 22 | 50.3 | results/patchcore_r18/pcb3/maps_default.npy |
| 23 | 50.3 | results/patchcore_wrn50/pcb3/maps_default.npy |
| 24 | 50.3 | results_final/patchcore_r18/pcb3/maps_default.npy |
| 25 | 50.3 | results_final/patchcore_r18/pcb4/maps_default.npy |
| 26 | 50.0 | results_final/patchcore_r18/candle/maps_default.npy |
| 27 | 50.0 | results_final/patchcore_r18/macaroni1/maps_default.npy |
| 28 | 50.0 | results_final/patchcore_r18/macaroni2/maps_default.npy |
| 29 | 50.0 | results_final/patchcore_r18/pcb1/maps_default.npy |
| 30 | 50.0 | results_final/patchcore_r18/pcb2/maps_default.npy |
| 31 | 40.0 | results_final/patchcore_r18/capsules/maps_default.npy |
| 32 | 37.5 | results/cae/pipe_fryum/maps_l2.npy |
| 33 | 37.5 | results/cae/pipe_fryum/maps_ssim.npy |
| 34 | 37.5 | results/padim/pipe_fryum/maps_default.npy |
| 35 | 37.5 | results/patchcore_r18/pipe_fryum/maps_default.npy |
| 36 | 37.5 | results/patchcore_wrn50/pipe_fryum/maps_default.npy |
| 37 | 37.5 | results_final/patchcore_r18/cashew/maps_default.npy |
| 38 | 37.5 | results_final/patchcore_r18/chewinggum/maps_default.npy |
| 39 | 37.5 | results_final/patchcore_r18/fryum/maps_default.npy |
| 40 | 37.5 | results_final/patchcore_r18/pipe_fryum/maps_default.npy |
| 41 | 21.0 | ARCHIVE/checkpoints/cae/pipe_fryum.pt |
| 42 | 21.0 | ARCHIVE/checkpoints/cae/pcb3.pt |
| 43 | 6.0 | code_snapshots/stage5_code.zip |
| 44 | 6.0 | code_snapshots/stage4_code_amendment4.zip |
| 45 | 6.0 | code_snapshots/stage3_code_e9f4302c.zip |
| 46 | 4.5 | session_2026-12-20/stage3_review/checks/verify-isolation_proxy/v5_sim/gpu_outputs_backup/proxy_maps_default.npy |
| 47 | 3.4 | session_2026-12-20/stage3_review/checks/verify-isolation_proxy/v5_sim/proxy_v3/cashew/images.npy |
| 48 | 3.4 | session_2026-12-20/stage3_review/checks/verify-isolation_proxy/v5_sim/proxy_v4/cashew/images.npy |
| 49 | 2.4 | spot-diff/.git/objects/pack/pack-6e5909269756422de36301250b235caae00b47ae.pack |
| 50 | 2.3 | spot-diff/figures/VisA_samples.png |

## 3. Largest 20 folders (all levels; parents include their subfolders)

| # | MB (on disk) | Files | Folder |
|---|---|---|---|
| 1 | 2,521.6 (1,352.3) | 27 | checkpoints |
| 2 | 1,831.6 | 12,037 | VisA |
| 3 | 1,169.3 | 12 | checkpoints/final |
| 4 | 1,169.3 | 12 | checkpoints/final/patchcore_r18 |
| 5 | 1,169.3 | 12 | checkpoints/validation |
| 6 | 1,169.3 | 12 | checkpoints/validation/patchcore_r18 |
| 7 | 1,169.3 | 12 | checkpoints/validation/patchcore_r18/p3_r0.1 |
| 8 | 1,089.6 | 6 | ARCHIVE/checkpoints |
| 9 | 732.0 | 2 | ARCHIVE/checkpoints/patchcore_wrn50 |
| 10 | 552.7 | 95 | results_final |
| 11 | 541.3 | 60 | results_final/patchcore_r18 |
| 12 | 444.5 | 57 | results |
| 13 | 315.6 | 2 | ARCHIVE/checkpoints/padim |
| 14 | 283.2 | 1,205 | VisA/pcb1 |
| 15 | 283.2 | 1,204 | VisA/pcb1/Data |
| 16 | 283.0 | 1,104 | VisA/pcb1/Data/Images |
| 17 | 261.2 | 1,202 | VisA/pcb2 |
| 18 | 261.1 | 1,201 | VisA/pcb2/Data |
| 19 | 260.9 | 1,101 | VisA/pcb2/Data/Images |
| 20 | 258.1 | 1,004 | VisA/pcb1/Data/Images/Normal |

## 4. Duplicate report

**Exact copies ≥ 0.1 MB** (separate files with identical SHA-256):

| MB | SHA-256 | Copy 1 | Copy 2 |
|---|---|---|---|
| 50.3 | 0b6198703f6b | results_final/patchcore_r18/pcb3/maps_default.npy | results/patchcore_r18/pcb3/maps_default.npy |
| 37.5 | 95e8f67ebe1e | results_final/patchcore_r18/pipe_fryum/maps_default.npy | results/patchcore_r18/pipe_fryum/maps_default.npy |
| 3.4 | 03d3255c5f72 | session_2026-12-20/stage3_review/checks/verify-isolation_proxy/v5_sim/proxy_v4/cashew/images.npy | session_2026-12-20/stage3_review/checks/verify-isolation_proxy/v5_sim/proxy_v3/cashew/images.npy |
| 0.6 | a48557e60333 | VisA/split_csv/1cls.csv | spot-diff/split_csv/1cls.csv |
| 0.6 | c3331eede15f | VisA/split_csv/2cls_highshot.csv | spot-diff/split_csv/2cls_highshot.csv |
| 0.6 | 5ca490e84cd7 | VisA/split_csv/2cls_fewshot.csv | spot-diff/split_csv/2cls_fewshot.csv |

**Small duplicates:** 251 groups under 0.1 MB, 10.9 MB redundant in all. Where they are: session_2026-12-20 (200); portable_patchcore_pkg + src (19); portable_patchcore_pkg + protocol (10); portable_patchcore_pkg + tests (9); spot-diff (2); code_snapshots + results_final_analysis (2).

**Hard links** (one physical file, two names; no extra disk): 12 pairs, all `checkpoints/validation/…/<category>.pt` ↔ `checkpoints/final/patchcore_r18/<category>.pt`, each verified SHA-256-identical.

**Archive:** no archive file duplicates any project file.

**Datasets:** one copy of VisA; no other image copies exist (the decoded caches were deleted). `spot-diff/split_csv/*.csv` duplicate `VisA/split_csv/*.csv`.

**Model weights (trial vs frozen):** `checkpoints/patchcore_r18/pcb3.pt` holds a memory bank byte-identical to `checkpoints/validation/…/pcb3.pt` (tensor `data/0`, 128,188,416 bytes); only metadata (`data.pkl`, serialization id) differs, so the files are not identical; `checkpoints/patchcore_r18/pipe_fryum.pt` holds a memory bank byte-identical to `checkpoints/validation/…/pipe_fryum.pt` (tensor `data/0`, 63,700,992 bytes); only metadata (`data.pkl`, serialization id) differs, so the files are not identical. Read from the zip containers; nothing was loaded.

**Code snapshots** (compared member by member with the current files):

| Archive | Members | Identical to current | Differ |
|---|---|---|---|
| code_snapshots/stage3_code_e9f4302c.zip | 59 | 54 | protocol/EVALUATION_PROTOCOL.md, protocol/protocol.json, protocol/protocol.sha256, src/config.py, tests/test_validation.py |
| code_snapshots/stage4_code_amendment4.zip | 59 | 56 | protocol/EVALUATION_PROTOCOL.md, protocol/protocol.json, protocol/protocol.sha256 |
| code_snapshots/stage5_code.zip | 65 | 65 | none |
| portable_patchcore_pkg.zip | 51 | 51 | none |

`portable_patchcore_pkg/` (folder) and `portable_patchcore_pkg.zip`: 51/51 files byte-identical.

## 5. Archive comparison

- **Contents:** 6 trial checkpoints (CAE, PaDiM, PatchCore-WRN50 for pcb3 and pipe_fryum), 1,089.6 MB, plus one hash manifest.
- **Unique:** every file; none duplicates anything in the project.
- **Historical value:** the only remaining copies of those trial models; their hashes match `manifest_archived_checkpoints.sha256` and the original trial manifest (verified earlier today).
- **More efficient preservation:** move the folder to external storage (keep the manifest with it), or apply NTFS compression in place (content and hashes unchanged).

## 6. A: safe candidates (verified duplicate or disposable)

| Path | MB | Why | Verified copy | SHA-256 | Recovers |
|---|---|---|---|---|---|
| `D:\Industrial-Anomaly-Detection\portable_patchcore_pkg` (folder only; **keep the zip**) | 0.3 | extracted copy of the zip beside it | `portable_patchcore_pkg.zip` | 51/51 files identical | 0.3 MB |

No `__pycache__`, `.pyc`, temporary, partial-download or other disposable files exist in either folder.

## 7. B: review before deletion (needs your approval)

| Path | MB | Why it might go | Verified copy | SHA-256 | What depends on it | Recovers |
|---|---|---|---|---|---|---|
| `D:\Industrial-Anomaly-Detection\checkpoints\patchcore_r18` | 183.0 | banks identical to the frozen pcb3/pipe_fryum models | tensor data only (not the files) | tensors match; files differ | the trial manifest (`manifest_before.sha256`) and the preflight integrity check read these two files; they are the trial's original models | 183.0 MB |
| `D:\Industrial-Anomaly-Detection-Archive\checkpoints` | 1,089.6 | not needed for stages 3-5 | **none: only copy** | unique | `manifest_archived_checkpoints.sha256` and the preflight check; only surviving trial CAE/PaDiM/WRN50 models. Better: move to external storage | 1,089.6 MB (from D:) |
| `D:\Industrial-Anomaly-Detection\results\patchcore_r18\pcb3\maps_default.npy` (50.3 MB) and `D:\Industrial-Anomaly-Detection\results\patchcore_r18\pipe_fryum\maps_default.npy` (37.5 MB) | 87.8 | byte-identical to the stage-4 maps | `results_final/patchcore_r18/…` | identical | trial record (manifest lists them). Safer: replace with hard links, as done for `final/` | 87.8 MB |
| `D:\Industrial-Anomaly-Detection\session_2026-12-20\stage3_review\checks` | 49.5 | about 60% synthetic result trees written by the review's test scripts; the rest is scripts, outputs and figures | **none:** deleting it also removes the check scripts | n/a | cited by `reviewer_findings.md` and `verifier_verdicts.md` | 49.5 MB |
| `D:\Industrial-Anomaly-Detection\session_2026-12-20\scratch_preserved\fg_eval_previews` | 7.2 | preview images; regenerable with `fg_eval.py` | no | n/a | supports the amendment-2 decision; regenerating needs the training cache | 7.2 MB |
| `D:\Industrial-Anomaly-Detection\spot-diff` | 6.7 | public repo clone; its split CSVs duplicate VisA's | GitHub amazon-science/spot-diff | CSVs identical | nothing in the pipeline; kept for provenance of the split | 6.7 MB |
| `D:\Industrial-Anomaly-Detection\portable_patchcore_pkg.zip` | 0.1 | older code package | folder copy above | identical | a code snapshot you asked to keep | 0.1 MB |

## 8. C: must preserve

| Item | MB |
|---|---|
| `VisA/` | 1,831.6 |
| `checkpoints/validation/` (+ the free hard links in `final/`) | 1,169.3 |
| `results_final/` | 552.7 |
| `results_final_analysis/` | 1.4 |
| `results_validation/` (incl. audit) | 28.1 |
| `results/` (trial evidence) | 444.5 |
| `protocol/` | 6.0 |
| `reports/` | 0.2 |
| `code_snapshots/` | 17.9 |
| `src/` | 0.2 |
| `tests/` | <0.1 |
| `session_2026-12-20/` records other than the items in B | 7.6 |
| root files: `HANDOFF_ANTIGRAVITY.md`, `run.py`, `run_validation.py`, requirements, `pytest.ini`, `check_gpu.py`, `cache/` notes | < 0.2 |

## 9. Estimated savings

| Option | Recovers | Trade-off |
|---|---|---|
| A only | 0.3 MB | none |
| Hard-link the two duplicate anomaly maps | 87.8 MB | one physical copy for both records |
| NTFS compression (below) | up to ~546 MB (rough) | a little CPU on reads; rewritten files lose compression |
| Move the archive to an external drive | 1,089.6 MB | keep the drive with the project |
| Delete all B items except the archive | about 334 MB | loses trial and review evidence |

**NTFS compression estimate** (transparent: same paths, bytes and SHA-256). Ratios come from zlib on 8 MB samples. Standard NTFS compression is weaker than zlib, so expect less; `compact /exe:lzx` would come closer. Treat these as rough upper figures:

| Data | MB now | Compressed/raw (sample) | Estimated saving |
|---|---|---|---|
| Trial checkpoints in the archive | 1,089.6 | 0.83 | ~190 MB |
| Frozen checkpoints (`checkpoints/validation/`) | 1,169.3 | 0.84 | ~188 MB |
| Stage-4 anomaly maps | 540.5 | 0.83 | ~93 MB |
| Trial anomaly maps | 438.8 | 0.83 | ~75 MB |

---

## Appendix: every folder

| Folder | MB (on disk) | Files | Main types | Class |
|---|---|---|---|---|
| (project root) | 5,475.5 (4,306.2) | 14,042 | .pt, .jpg, .npy | mixed |
| cache | <0.1 | 2 | .sha256, .md | essential (tiny) |
| checkpoints | 2,521.6 (1,352.3) | 27 | .pt, .md | essential |
| checkpoints/final | 1,169.3 | 12 | .pt | essential (no cost) |
| checkpoints/final/patchcore_r18 | 1,169.3 | 12 | .pt | essential (no cost) |
| checkpoints/patchcore_r18 | 183.0 | 2 | .pt | historical; tensor-duplicate |
| checkpoints/validation | 1,169.3 | 12 | .pt | essential |
| checkpoints/validation/patchcore_r18 | 1,169.3 | 12 | .pt | essential |
| checkpoints/validation/patchcore_r18/p3_r0.1 | 1,169.3 | 12 | .pt | essential |
| code_snapshots | 17.9 | 6 | .zip, .txt | essential |
| code_snapshots/stage5_logs | <0.1 | 1 | .txt | essential |
| code_snapshots/test_runs | <0.1 | 2 | .txt | essential |
| portable_patchcore_pkg | 0.3 | 51 | .py, .json, .md | duplicated (of the zip) |
| portable_patchcore_pkg/protocol | 0.1 | 12 | .json, .md, .sha256 | duplicated (of the zip) |
| portable_patchcore_pkg/src | 0.2 | 22 | .py | duplicated (of the zip) |
| portable_patchcore_pkg/src/methods | <0.1 | 4 | .py | duplicated (of the zip) |
| portable_patchcore_pkg/tests | <0.1 | 10 | .py | duplicated (of the zip) |
| protocol | 6.0 | 25 | .png, .json, .md | essential |
| protocol/stage2_checks | 2.1 | 6 | .png, .py, .txt | essential |
| protocol/stage3_preflight | 3.8 | 3 | .png | essential |
| reports | 0.2 | 13 | .md, .patch, .sha256 | essential |
| results | 444.5 | 57 | .npy, .png, .npz | historical evidence |
| results/cae | 177.5 | 13 | .npy, .npz, .json | historical evidence |
| results/cae/pcb3 | 101.5 | 7 | .npy, .npz, .json | historical evidence |
| results/cae/pipe_fryum | 76.0 | 6 | .npy, .npz, .json | historical evidence |
| results/figures | 3.2 | 2 | .png | historical evidence |
| results/logs | 0.1 | 5 | .csv, .txt | historical evidence |
| results/padim | 87.9 | 11 | .npy, .npz, .json | historical evidence |
| results/padim/pcb3 | 50.3 | 6 | .npy, .npz, .json | historical evidence |
| results/padim/pipe_fryum | 37.6 | 5 | .npy, .npz, .json | historical evidence |
| results/patchcore_r18 | 87.9 | 11 | .npy, .npz, .json | historical evidence |
| results/patchcore_r18/pcb3 | 50.3 | 6 | .npy, .npz, .json | historical evidence |
| results/patchcore_r18/pipe_fryum | 37.6 | 5 | .npy, .npz, .json | historical evidence |
| results/patchcore_wrn50 | 87.9 | 11 | .npy, .npz, .json | historical evidence |
| results/patchcore_wrn50/pcb3 | 50.3 | 6 | .npy, .npz, .json | historical evidence |
| results/patchcore_wrn50/pipe_fryum | 37.6 | 5 | .npy, .npz, .json | historical evidence |
| results_final | 552.7 | 95 | .npy, .png, .npz | essential |
| results_final/figures | 11.3 | 12 | .png | essential |
| results_final/logs | <0.1 | 13 | .txt | essential |
| results_final/patchcore_r18 | 541.3 | 60 | .npy, .npz, .json | essential |
| results_final/patchcore_r18/candle | 50.1 | 5 | .npy, .npz, .json | essential |
| results_final/patchcore_r18/capsules | 40.1 | 5 | .npy, .npz, .json | essential |
| results_final/patchcore_r18/cashew | 37.6 | 5 | .npy, .npz, .json | essential |
| results_final/patchcore_r18/chewinggum | 37.6 | 5 | .npy, .npz, .json | essential |
| results_final/patchcore_r18/fryum | 37.6 | 5 | .npy, .npz, .json | essential |
| results_final/patchcore_r18/macaroni1 | 50.1 | 5 | .npy, .npz, .json | essential |
| results_final/patchcore_r18/macaroni2 | 50.1 | 5 | .npy, .npz, .json | essential |
| results_final/patchcore_r18/pcb1 | 50.1 | 5 | .npy, .npz, .json | essential |
| results_final/patchcore_r18/pcb2 | 50.1 | 5 | .npy, .npz, .json | essential |
| results_final/patchcore_r18/pcb3 | 50.3 | 5 | .npy, .npz, .json | essential |
| results_final/patchcore_r18/pcb4 | 50.3 | 5 | .npy, .npz, .json | essential |
| results_final/patchcore_r18/pipe_fryum | 37.6 | 5 | .npy, .npz, .json | essential |
| results_final_analysis | 1.4 | 19 | .npz, .json, .csv | essential |
| results_final_analysis/diagnostics | <0.1 | 1 | .txt | essential |
| results_validation | 28.1 | 133 | .png, .npz, .json | essential |
| results_validation/audit_stage3 | 26.8 | 55 | .png, .json, .md | essential (audit record) |
| results_validation/audit_stage3/category_visualizations | 26.4 | 46 | .png | essential (audit record) |
| results_validation/audit_stage3/category_visualizations/candle | 2.2 | 5 | .png | essential (audit record) |
| results_validation/audit_stage3/category_visualizations/capsules | 3.4 | 5 | .png | essential (audit record) |
| results_validation/audit_stage3/category_visualizations/cashew | 3.8 | 5 | .png | essential (audit record) |
| results_validation/audit_stage3/category_visualizations/chewinggum | 2.9 | 5 | .png | essential (audit record) |
| results_validation/audit_stage3/category_visualizations/pcb1 | 3.3 | 5 | .png | essential (audit record) |
| results_validation/audit_stage3/category_visualizations/pcb2 | 3.3 | 5 | .png | essential (audit record) |
| results_validation/audit_stage3/category_visualizations/pcb3 | 3.0 | 5 | .png | essential (audit record) |
| results_validation/audit_stage3/category_visualizations/pcb4 | 2.8 | 5 | .png | essential (audit record) |
| results_validation/audit_stage3/category_visualizations/pipe_fryum | 1.7 | 5 | .png | essential (audit record) |
| results_validation/audit_stage3/scripts | 0.3 | 3 | .json, .py | essential (audit record) |
| results_validation/logs | <0.1 | 13 | .txt | essential |
| results_validation/patchcore_r18 | 1.2 | 60 | .npz, .json, .txt | essential |
| results_validation/patchcore_r18/p3_r0.1 | 1.2 | 60 | .npz, .json, .txt | essential |
| results_validation/patchcore_r18/p3_r0.1/candle | 0.1 | 5 | .npz, .json, .txt | essential |
| results_validation/patchcore_r18/p3_r0.1/capsules | 0.1 | 5 | .npz, .json, .txt | essential |
| results_validation/patchcore_r18/p3_r0.1/cashew | 0.1 | 5 | .npz, .json, .txt | essential |
| results_validation/patchcore_r18/p3_r0.1/chewinggum | 0.1 | 5 | .npz, .json, .txt | essential |
| results_validation/patchcore_r18/p3_r0.1/fryum | 0.1 | 5 | .npz, .json, .txt | essential |
| results_validation/patchcore_r18/p3_r0.1/macaroni1 | 0.1 | 5 | .npz, .json, .txt | essential |
| results_validation/patchcore_r18/p3_r0.1/macaroni2 | 0.1 | 5 | .npz, .json, .txt | essential |
| results_validation/patchcore_r18/p3_r0.1/pcb1 | 0.1 | 5 | .npz, .json, .txt | essential |
| results_validation/patchcore_r18/p3_r0.1/pcb2 | 0.1 | 5 | .npz, .json, .txt | essential |
| results_validation/patchcore_r18/p3_r0.1/pcb3 | 0.1 | 5 | .npz, .json, .txt | essential |
| results_validation/patchcore_r18/p3_r0.1/pcb4 | 0.1 | 5 | .npz, .json, .txt | essential |
| results_validation/patchcore_r18/p3_r0.1/pipe_fryum | 0.1 | 5 | .npz, .json, .txt | essential |
| session_2026-12-20 | 64.3 | 1,489 | .npz, .npy, .png | historical evidence |
| session_2026-12-20/review_partial | 6.6 | 29 | .jsonl, .md, .py | historical evidence |
| session_2026-12-20/review_partial/reviewer_checks | 0.1 | 18 | .py | historical evidence |
| session_2026-12-20/review_partial/reviewer_checks/cae_pipeline | <0.1 | 2 | .py | historical evidence |
| session_2026-12-20/review_partial/reviewer_checks/data | <0.1 | 7 | .py | historical evidence |
| session_2026-12-20/review_partial/reviewer_checks/metrics | <0.1 | 5 | .py | historical evidence |
| session_2026-12-20/review_partial/reviewer_checks/padim_patchcore | <0.1 | 4 | .py | historical evidence |
| session_2026-12-20/review_partial/transcripts | 6.5 | 8 | .jsonl, .json | historical evidence |
| session_2026-12-20/review_resumed | 0.6 | 65 | .txt, .py, .md | historical evidence |
| session_2026-12-20/review_resumed/checks | 0.1 | 52 | .py, .txt | historical evidence |
| session_2026-12-20/review_resumed/checks/cae_pipeline | <0.1 | 5 | .py | historical evidence |
| session_2026-12-20/review_resumed/checks/data | <0.1 | 9 | .py | historical evidence |
| session_2026-12-20/review_resumed/checks/metrics | <0.1 | 16 | .py, .txt | historical evidence |
| session_2026-12-20/review_resumed/checks/padim_patchcore | <0.1 | 8 | .py | historical evidence |
| session_2026-12-20/review_resumed/checks/verify-cae_pipeline | <0.1 | 1 | .py | historical evidence |
| session_2026-12-20/review_resumed/checks/verify-data | <0.1 | 2 | .py | historical evidence |
| session_2026-12-20/review_resumed/checks/verify-metrics | <0.1 | 10 | .py, .txt | historical evidence |
| session_2026-12-20/review_resumed/checks/verify-padim_patchcore | <0.1 | 1 | .py | historical evidence |
| session_2026-12-20/scratch_preserved | 7.3 | 70 | .png, .py, .md | historical |
| session_2026-12-20/scratch_preserved/fg_eval_previews | 7.2 | 36 | .png | historical |
| session_2026-12-20/scratch_preserved/review_check_scripts | 0.1 | 18 | .py | historical |
| session_2026-12-20/scratch_preserved/review_check_scripts/cae_pipeline | <0.1 | 2 | .py | historical |
| session_2026-12-20/scratch_preserved/review_check_scripts/data | <0.1 | 7 | .py | historical |
| session_2026-12-20/scratch_preserved/review_check_scripts/metrics | <0.1 | 5 | .py | historical |
| session_2026-12-20/scratch_preserved/review_check_scripts/padim_patchcore | <0.1 | 4 | .py | historical |
| session_2026-12-20/scripts | <0.1 | 8 | .py, .ps1 | historical evidence |
| session_2026-12-20/stage3_review | 49.7 | 1,316 | .npz, .npy, .png | historical evidence |
| session_2026-12-20/stage3_review/checks | 49.5 | 1,309 | .npz, .npy, .png | historical evidence |
| session_2026-12-20/stage3_review/checks/isolation_proxy | 6.0 | 31 | .png, .txt, .py | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/isolation_proxy/fp_demo | <0.1 | 1 | .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/isolation_proxy/fp_demo/cashew | <0.1 | 1 | .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/isolation_proxy/rebuilt | 0 | 0 | - | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/isolation_proxy/rebuilt/cashew | 0 | 0 | - | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/methods | 0.1 | 21 | .py, .txt | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/methods/trial_code | 0.1 | 12 | .txt, .py | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/preflight_protocol | <0.1 | 15 | .py, .txt | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection | 10.5 | 487 | .npz, .json, .py | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c2_results | 3.0 | 167 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c2_results/c1 | 0.3 | 18 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c2_results/c1/padim | 0.3 | 18 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c2_results/c1/padim/baseline | 0.1 | 6 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c2_results/c1/padim/baseline/a | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c2_results/c1/padim/baseline/b | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c2_results/c1/padim/baseline/c | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c2_results/c1/padim/dims200 | 0.1 | 6 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c2_results/c1/padim/dims200/a | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c2_results/c1/padim/dims200/b | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c2_results/c1/padim/dims200/c | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c2_results/c1/padim/wrn50_dims100 | 0.1 | 6 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c2_results/c1/padim/wrn50_dims100/a | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c2_results/c1/padim/wrn50_dims100/b | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c2_results/c1/padim/wrn50_dims100/c | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c2_results/c10 | 0.3 | 18 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c2_results/c10/padim | 0.3 | 18 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c2_results/c10/padim/baseline | 0.1 | 6 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c2_results/c10/padim/baseline/a | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c2_results/c10/padim/baseline/b | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c2_results/c10/padim/baseline/c | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c2_results/c10/padim/dims200 | 0.1 | 6 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c2_results/c10/padim/dims200/a | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c2_results/c10/padim/dims200/b | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c2_results/c10/padim/dims200/c | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c2_results/c10/padim/wrn50_dims100 | 0.1 | 6 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c2_results/c10/padim/wrn50_dims100/a | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c2_results/c10/padim/wrn50_dims100/b | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c2_results/c10/padim/wrn50_dims100/c | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c2_results/c2 | 0.3 | 18 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c2_results/c2/padim | 0.3 | 18 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c2_results/c2/padim/baseline | 0.1 | 6 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c2_results/c2/padim/baseline/a | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c2_results/c2/padim/baseline/b | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c2_results/c2/padim/baseline/c | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c2_results/c2/padim/dims200 | 0.1 | 6 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c2_results/c2/padim/dims200/a | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c2_results/c2/padim/dims200/b | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c2_results/c2/padim/dims200/c | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c2_results/c2/padim/wrn50_dims100 | 0.1 | 6 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c2_results/c2/padim/wrn50_dims100/a | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c2_results/c2/padim/wrn50_dims100/b | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c2_results/c2/padim/wrn50_dims100/c | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c2_results/c3 | 0.3 | 18 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c2_results/c3/padim | 0.3 | 18 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c2_results/c3/padim/baseline | 0.1 | 6 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c2_results/c3/padim/baseline/a | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c2_results/c3/padim/baseline/b | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c2_results/c3/padim/baseline/c | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c2_results/c3/padim/dims200 | 0.1 | 6 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c2_results/c3/padim/dims200/a | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c2_results/c3/padim/dims200/b | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c2_results/c3/padim/dims200/c | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c2_results/c3/padim/wrn50_dims100 | 0.1 | 6 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c2_results/c3/padim/wrn50_dims100/a | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c2_results/c3/padim/wrn50_dims100/b | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c2_results/c3/padim/wrn50_dims100/c | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c2_results/c4 | 0.3 | 18 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c2_results/c4/padim | 0.3 | 18 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c2_results/c4/padim/baseline | 0.1 | 6 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c2_results/c4/padim/baseline/a | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c2_results/c4/padim/baseline/b | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c2_results/c4/padim/baseline/c | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c2_results/c4/padim/dims200 | 0.1 | 6 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c2_results/c4/padim/dims200/a | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c2_results/c4/padim/dims200/b | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c2_results/c4/padim/dims200/c | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c2_results/c4/padim/wrn50_dims100 | 0.1 | 6 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c2_results/c4/padim/wrn50_dims100/a | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c2_results/c4/padim/wrn50_dims100/b | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c2_results/c4/padim/wrn50_dims100/c | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c2_results/c5 | 0.3 | 18 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c2_results/c5/padim | 0.3 | 18 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c2_results/c5/padim/baseline | 0.1 | 6 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c2_results/c5/padim/baseline/a | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c2_results/c5/padim/baseline/b | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c2_results/c5/padim/baseline/c | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c2_results/c5/padim/dims200 | 0.1 | 6 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c2_results/c5/padim/dims200/a | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c2_results/c5/padim/dims200/b | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c2_results/c5/padim/dims200/c | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c2_results/c5/padim/wrn50_dims100 | 0.1 | 6 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c2_results/c5/padim/wrn50_dims100/a | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c2_results/c5/padim/wrn50_dims100/b | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c2_results/c5/padim/wrn50_dims100/c | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c2_results/c6 | 0.3 | 18 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c2_results/c6/padim | 0.3 | 18 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c2_results/c6/padim/baseline | 0.1 | 6 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c2_results/c6/padim/baseline/a | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c2_results/c6/padim/baseline/b | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c2_results/c6/padim/baseline/c | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c2_results/c6/padim/dims200 | 0.1 | 6 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c2_results/c6/padim/dims200/a | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c2_results/c6/padim/dims200/b | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c2_results/c6/padim/dims200/c | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c2_results/c6/padim/wrn50_dims100 | 0.1 | 6 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c2_results/c6/padim/wrn50_dims100/a | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c2_results/c6/padim/wrn50_dims100/b | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c2_results/c6/padim/wrn50_dims100/c | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c2_results/c7 | 0.7 | 24 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c2_results/c7/patchcore_r18 | 0.7 | 24 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c2_results/c7/patchcore_r18/p3_r0.01 | 0.2 | 6 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c2_results/c7/patchcore_r18/p3_r0.01/a | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c2_results/c7/patchcore_r18/p3_r0.01/b | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c2_results/c7/patchcore_r18/p3_r0.01/c | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c2_results/c7/patchcore_r18/p3_r0.1 | 0.2 | 6 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c2_results/c7/patchcore_r18/p3_r0.1/a | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c2_results/c7/patchcore_r18/p3_r0.1/b | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c2_results/c7/patchcore_r18/p3_r0.1/c | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c2_results/c7/patchcore_r18/p5_r0.01 | 0.2 | 6 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c2_results/c7/patchcore_r18/p5_r0.01/a | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c2_results/c7/patchcore_r18/p5_r0.01/b | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c2_results/c7/patchcore_r18/p5_r0.01/c | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c2_results/c7/patchcore_r18/p5_r0.1 | 0.2 | 6 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c2_results/c7/patchcore_r18/p5_r0.1/a | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c2_results/c7/patchcore_r18/p5_r0.1/b | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c2_results/c7/patchcore_r18/p5_r0.1/c | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c2_results/c8 | 0.2 | 17 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c2_results/c8/padim | 0.2 | 17 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c2_results/c8/padim/baseline | 0.1 | 6 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c2_results/c8/padim/baseline/a | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c2_results/c8/padim/baseline/b | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c2_results/c8/padim/baseline/c | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c2_results/c8/padim/dims200 | 0.1 | 5 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c2_results/c8/padim/dims200/a | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c2_results/c8/padim/dims200/b | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c2_results/c8/padim/dims200/c | <0.1 | 1 | .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c2_results/c8/padim/wrn50_dims100 | 0.1 | 6 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c2_results/c8/padim/wrn50_dims100/a | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c2_results/c8/padim/wrn50_dims100/b | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c2_results/c8/padim/wrn50_dims100/c | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c3_results | 0.3 | 11 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c3_results/patchcore_r18 | 0.3 | 11 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c3_results/patchcore_r18/p3_r0.01 | <0.1 | 3 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c3_results/patchcore_r18/p3_r0.01/pipe_fryum | <0.1 | 3 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c3_results/patchcore_r18/p3_r0.1 | 0.2 | 4 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c3_results/patchcore_r18/p3_r0.1/pipe_fryum | 0.2 | 4 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c3_results/patchcore_r18/p5_r0.1 | 0.2 | 4 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c3_results/patchcore_r18/p5_r0.1/pipe_fryum | 0.2 | 4 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c4_results | <0.1 | 25 | .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c4_results/cae | <0.1 | 2 | .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c4_results/cae/baseline | <0.1 | 2 | .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c4_results/cae/baseline/candle | <0.1 | 2 | .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c4_results/padim | <0.1 | 6 | .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c4_results/padim/baseline | <0.1 | 2 | .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c4_results/padim/baseline/candle | <0.1 | 2 | .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c4_results/padim/dims200 | <0.1 | 2 | .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c4_results/padim/dims200/candle | <0.1 | 2 | .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c4_results/padim/wrn50_dims100 | <0.1 | 2 | .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c4_results/padim/wrn50_dims100/candle | <0.1 | 2 | .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c4_results/patchcore_r18 | <0.1 | 8 | .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c4_results/patchcore_r18/p3_r0.01 | <0.1 | 2 | .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c4_results/patchcore_r18/p3_r0.01/candle | <0.1 | 2 | .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c4_results/patchcore_r18/p3_r0.1 | <0.1 | 2 | .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c4_results/patchcore_r18/p3_r0.1/candle | <0.1 | 2 | .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c4_results/patchcore_r18/p5_r0.01 | <0.1 | 2 | .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c4_results/patchcore_r18/p5_r0.01/candle | <0.1 | 2 | .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c4_results/patchcore_r18/p5_r0.1 | <0.1 | 2 | .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c4_results/patchcore_r18/p5_r0.1/candle | <0.1 | 2 | .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c4_results/patchcore_wrn50 | <0.1 | 9 | .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c4_results/patchcore_wrn50/p3_r0.01 | <0.1 | 2 | .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c4_results/patchcore_wrn50/p3_r0.01/candle | <0.1 | 2 | .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c4_results/patchcore_wrn50/p3_r0.1 | <0.1 | 3 | .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c4_results/patchcore_wrn50/p3_r0.1/candle | <0.1 | 2 | .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c4_results/patchcore_wrn50/p3_r0.1/pcb1 | <0.1 | 1 | .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c4_results/patchcore_wrn50/p5_r0.01 | <0.1 | 2 | .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c4_results/patchcore_wrn50/p5_r0.01/candle | <0.1 | 2 | .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c4_results/patchcore_wrn50/p5_r0.1 | <0.1 | 2 | .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c4_results/patchcore_wrn50/p5_r0.1/candle | <0.1 | 2 | .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c5_results | 0.1 | 4 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c5_results/padim | 0.1 | 4 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c5_results/padim/baseline | 0.1 | 4 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c5_results/padim/baseline/candle | 0.1 | 4 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results | 7.1 | 264 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/padim | 1.1 | 72 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/padim/baseline | 0.4 | 24 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/padim/baseline/candle | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/padim/baseline/capsules | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/padim/baseline/cashew | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/padim/baseline/chewinggum | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/padim/baseline/fryum | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/padim/baseline/macaroni1 | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/padim/baseline/macaroni2 | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/padim/baseline/pcb1 | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/padim/baseline/pcb2 | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/padim/baseline/pcb3 | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/padim/baseline/pcb4 | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/padim/baseline/pipe_fryum | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/padim/dims200 | 0.4 | 24 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/padim/dims200/candle | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/padim/dims200/capsules | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/padim/dims200/cashew | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/padim/dims200/chewinggum | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/padim/dims200/fryum | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/padim/dims200/macaroni1 | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/padim/dims200/macaroni2 | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/padim/dims200/pcb1 | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/padim/dims200/pcb2 | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/padim/dims200/pcb3 | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/padim/dims200/pcb4 | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/padim/dims200/pipe_fryum | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/padim/wrn50_dims100 | 0.4 | 24 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/padim/wrn50_dims100/candle | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/padim/wrn50_dims100/capsules | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/padim/wrn50_dims100/cashew | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/padim/wrn50_dims100/chewinggum | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/padim/wrn50_dims100/fryum | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/padim/wrn50_dims100/macaroni1 | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/padim/wrn50_dims100/macaroni2 | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/padim/wrn50_dims100/pcb1 | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/padim/wrn50_dims100/pcb2 | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/padim/wrn50_dims100/pcb3 | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/padim/wrn50_dims100/pcb4 | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/padim/wrn50_dims100/pipe_fryum | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/patchcore_r18 | 3.0 | 96 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/patchcore_r18/p3_r0.01 | 0.7 | 24 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/patchcore_r18/p3_r0.01/candle | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/patchcore_r18/p3_r0.01/capsules | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/patchcore_r18/p3_r0.01/cashew | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/patchcore_r18/p3_r0.01/chewinggum | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/patchcore_r18/p3_r0.01/fryum | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/patchcore_r18/p3_r0.01/macaroni1 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/patchcore_r18/p3_r0.01/macaroni2 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/patchcore_r18/p3_r0.01/pcb1 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/patchcore_r18/p3_r0.01/pcb2 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/patchcore_r18/p3_r0.01/pcb3 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/patchcore_r18/p3_r0.01/pcb4 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/patchcore_r18/p3_r0.01/pipe_fryum | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/patchcore_r18/p3_r0.1 | 0.7 | 24 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/patchcore_r18/p3_r0.1/candle | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/patchcore_r18/p3_r0.1/capsules | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/patchcore_r18/p3_r0.1/cashew | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/patchcore_r18/p3_r0.1/chewinggum | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/patchcore_r18/p3_r0.1/fryum | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/patchcore_r18/p3_r0.1/macaroni1 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/patchcore_r18/p3_r0.1/macaroni2 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/patchcore_r18/p3_r0.1/pcb1 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/patchcore_r18/p3_r0.1/pcb2 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/patchcore_r18/p3_r0.1/pcb3 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/patchcore_r18/p3_r0.1/pcb4 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/patchcore_r18/p3_r0.1/pipe_fryum | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/patchcore_r18/p5_r0.01 | 0.7 | 24 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/patchcore_r18/p5_r0.01/candle | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/patchcore_r18/p5_r0.01/capsules | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/patchcore_r18/p5_r0.01/cashew | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/patchcore_r18/p5_r0.01/chewinggum | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/patchcore_r18/p5_r0.01/fryum | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/patchcore_r18/p5_r0.01/macaroni1 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/patchcore_r18/p5_r0.01/macaroni2 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/patchcore_r18/p5_r0.01/pcb1 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/patchcore_r18/p5_r0.01/pcb2 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/patchcore_r18/p5_r0.01/pcb3 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/patchcore_r18/p5_r0.01/pcb4 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/patchcore_r18/p5_r0.01/pipe_fryum | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/patchcore_r18/p5_r0.1 | 0.7 | 24 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/patchcore_r18/p5_r0.1/candle | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/patchcore_r18/p5_r0.1/capsules | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/patchcore_r18/p5_r0.1/cashew | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/patchcore_r18/p5_r0.1/chewinggum | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/patchcore_r18/p5_r0.1/fryum | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/patchcore_r18/p5_r0.1/macaroni1 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/patchcore_r18/p5_r0.1/macaroni2 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/patchcore_r18/p5_r0.1/pcb1 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/patchcore_r18/p5_r0.1/pcb2 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/patchcore_r18/p5_r0.1/pcb3 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/patchcore_r18/p5_r0.1/pcb4 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/patchcore_r18/p5_r0.1/pipe_fryum | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/patchcore_wrn50 | 3.0 | 96 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/patchcore_wrn50/p3_r0.01 | 0.7 | 24 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/patchcore_wrn50/p3_r0.01/candle | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/patchcore_wrn50/p3_r0.01/capsules | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/patchcore_wrn50/p3_r0.01/cashew | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/patchcore_wrn50/p3_r0.01/chewinggum | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/patchcore_wrn50/p3_r0.01/fryum | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/patchcore_wrn50/p3_r0.01/macaroni1 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/patchcore_wrn50/p3_r0.01/macaroni2 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/patchcore_wrn50/p3_r0.01/pcb1 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/patchcore_wrn50/p3_r0.01/pcb2 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/patchcore_wrn50/p3_r0.01/pcb3 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/patchcore_wrn50/p3_r0.01/pcb4 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/patchcore_wrn50/p3_r0.01/pipe_fryum | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/patchcore_wrn50/p3_r0.1 | 0.7 | 24 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/patchcore_wrn50/p3_r0.1/candle | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/patchcore_wrn50/p3_r0.1/capsules | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/patchcore_wrn50/p3_r0.1/cashew | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/patchcore_wrn50/p3_r0.1/chewinggum | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/patchcore_wrn50/p3_r0.1/fryum | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/patchcore_wrn50/p3_r0.1/macaroni1 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/patchcore_wrn50/p3_r0.1/macaroni2 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/patchcore_wrn50/p3_r0.1/pcb1 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/patchcore_wrn50/p3_r0.1/pcb2 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/patchcore_wrn50/p3_r0.1/pcb3 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/patchcore_wrn50/p3_r0.1/pcb4 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/patchcore_wrn50/p3_r0.1/pipe_fryum | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/patchcore_wrn50/p5_r0.01 | 0.7 | 24 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/patchcore_wrn50/p5_r0.01/candle | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/patchcore_wrn50/p5_r0.01/capsules | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/patchcore_wrn50/p5_r0.01/cashew | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/patchcore_wrn50/p5_r0.01/chewinggum | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/patchcore_wrn50/p5_r0.01/fryum | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/patchcore_wrn50/p5_r0.01/macaroni1 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/patchcore_wrn50/p5_r0.01/macaroni2 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/patchcore_wrn50/p5_r0.01/pcb1 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/patchcore_wrn50/p5_r0.01/pcb2 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/patchcore_wrn50/p5_r0.01/pcb3 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/patchcore_wrn50/p5_r0.01/pcb4 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/patchcore_wrn50/p5_r0.01/pipe_fryum | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/patchcore_wrn50/p5_r0.1 | 0.7 | 24 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/patchcore_wrn50/p5_r0.1/candle | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/patchcore_wrn50/p5_r0.1/capsules | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/patchcore_wrn50/p5_r0.1/cashew | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/patchcore_wrn50/p5_r0.1/chewinggum | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/patchcore_wrn50/p5_r0.1/fryum | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/patchcore_wrn50/p5_r0.1/macaroni1 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/patchcore_wrn50/p5_r0.1/macaroni2 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/patchcore_wrn50/p5_r0.1/pcb1 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/patchcore_wrn50/p5_r0.1/pcb2 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/patchcore_wrn50/p5_r0.1/pcb3 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/patchcore_wrn50/p5_r0.1/pcb4 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/validation_selection/c7_results/patchcore_wrn50/p5_r0.1/pipe_fryum | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-isolation_proxy | 13.9 | 31 | .npy, .png, .npz | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-isolation_proxy/v5_sim | 13.6 | 13 | .npy, .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-isolation_proxy/v5_sim/gpu_outputs_backup | 4.5 | 3 | .npy, .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-isolation_proxy/v5_sim/proxy_v3 | 4.5 | 3 | .npy, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-isolation_proxy/v5_sim/proxy_v3/cashew | 4.5 | 3 | .npy, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-isolation_proxy/v5_sim/proxy_v4 | 4.5 | 3 | .npy, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-isolation_proxy/v5_sim/proxy_v4/cashew | 4.5 | 3 | .npy, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-isolation_proxy/v5_sim/results | 0.1 | 4 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-isolation_proxy/v5_sim/results/padim | 0.1 | 4 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-isolation_proxy/v5_sim/results/padim/baseline | 0.1 | 4 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-isolation_proxy/v5_sim/results/padim/baseline/cashew | 0.1 | 4 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-methods | <0.1 | 10 | .py, .txt | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-preflight_protocol | <0.1 | 8 | .py, .txt | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection | 18.9 | 706 | .npz, .json, .py | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results | 15.9 | 602 | .npz, .json, .md | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete | 7.5 | 290 | .npz, .json, .md | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/cae | 0.4 | 24 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/cae/baseline | 0.4 | 24 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/cae/baseline/candle | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/cae/baseline/capsules | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/cae/baseline/cashew | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/cae/baseline/chewinggum | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/cae/baseline/fryum | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/cae/baseline/macaroni1 | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/cae/baseline/macaroni2 | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/cae/baseline/pcb1 | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/cae/baseline/pcb2 | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/cae/baseline/pcb3 | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/cae/baseline/pcb4 | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/cae/baseline/pipe_fryum | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/padim | 1.1 | 72 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/padim/baseline | 0.4 | 24 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/padim/baseline/candle | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/padim/baseline/capsules | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/padim/baseline/cashew | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/padim/baseline/chewinggum | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/padim/baseline/fryum | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/padim/baseline/macaroni1 | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/padim/baseline/macaroni2 | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/padim/baseline/pcb1 | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/padim/baseline/pcb2 | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/padim/baseline/pcb3 | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/padim/baseline/pcb4 | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/padim/baseline/pipe_fryum | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/padim/dims200 | 0.4 | 24 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/padim/dims200/candle | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/padim/dims200/capsules | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/padim/dims200/cashew | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/padim/dims200/chewinggum | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/padim/dims200/fryum | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/padim/dims200/macaroni1 | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/padim/dims200/macaroni2 | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/padim/dims200/pcb1 | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/padim/dims200/pcb2 | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/padim/dims200/pcb3 | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/padim/dims200/pcb4 | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/padim/dims200/pipe_fryum | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/padim/wrn50_dims100 | 0.4 | 24 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/padim/wrn50_dims100/candle | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/padim/wrn50_dims100/capsules | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/padim/wrn50_dims100/cashew | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/padim/wrn50_dims100/chewinggum | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/padim/wrn50_dims100/fryum | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/padim/wrn50_dims100/macaroni1 | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/padim/wrn50_dims100/macaroni2 | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/padim/wrn50_dims100/pcb1 | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/padim/wrn50_dims100/pcb2 | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/padim/wrn50_dims100/pcb3 | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/padim/wrn50_dims100/pcb4 | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/padim/wrn50_dims100/pipe_fryum | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/patchcore_r18 | 3.0 | 96 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/patchcore_r18/p3_r0.01 | 0.7 | 24 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/patchcore_r18/p3_r0.01/candle | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/patchcore_r18/p3_r0.01/capsules | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/patchcore_r18/p3_r0.01/cashew | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/patchcore_r18/p3_r0.01/chewinggum | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/patchcore_r18/p3_r0.01/fryum | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/patchcore_r18/p3_r0.01/macaroni1 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/patchcore_r18/p3_r0.01/macaroni2 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/patchcore_r18/p3_r0.01/pcb1 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/patchcore_r18/p3_r0.01/pcb2 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/patchcore_r18/p3_r0.01/pcb3 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/patchcore_r18/p3_r0.01/pcb4 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/patchcore_r18/p3_r0.01/pipe_fryum | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/patchcore_r18/p3_r0.1 | 0.7 | 24 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/patchcore_r18/p3_r0.1/candle | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/patchcore_r18/p3_r0.1/capsules | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/patchcore_r18/p3_r0.1/cashew | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/patchcore_r18/p3_r0.1/chewinggum | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/patchcore_r18/p3_r0.1/fryum | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/patchcore_r18/p3_r0.1/macaroni1 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/patchcore_r18/p3_r0.1/macaroni2 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/patchcore_r18/p3_r0.1/pcb1 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/patchcore_r18/p3_r0.1/pcb2 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/patchcore_r18/p3_r0.1/pcb3 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/patchcore_r18/p3_r0.1/pcb4 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/patchcore_r18/p3_r0.1/pipe_fryum | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/patchcore_r18/p5_r0.01 | 0.7 | 24 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/patchcore_r18/p5_r0.01/candle | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/patchcore_r18/p5_r0.01/capsules | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/patchcore_r18/p5_r0.01/cashew | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/patchcore_r18/p5_r0.01/chewinggum | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/patchcore_r18/p5_r0.01/fryum | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/patchcore_r18/p5_r0.01/macaroni1 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/patchcore_r18/p5_r0.01/macaroni2 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/patchcore_r18/p5_r0.01/pcb1 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/patchcore_r18/p5_r0.01/pcb2 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/patchcore_r18/p5_r0.01/pcb3 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/patchcore_r18/p5_r0.01/pcb4 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/patchcore_r18/p5_r0.01/pipe_fryum | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/patchcore_r18/p5_r0.1 | 0.7 | 24 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/patchcore_r18/p5_r0.1/candle | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/patchcore_r18/p5_r0.1/capsules | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/patchcore_r18/p5_r0.1/cashew | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/patchcore_r18/p5_r0.1/chewinggum | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/patchcore_r18/p5_r0.1/fryum | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/patchcore_r18/p5_r0.1/macaroni1 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/patchcore_r18/p5_r0.1/macaroni2 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/patchcore_r18/p5_r0.1/pcb1 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/patchcore_r18/p5_r0.1/pcb2 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/patchcore_r18/p5_r0.1/pcb3 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/patchcore_r18/p5_r0.1/pcb4 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/patchcore_r18/p5_r0.1/pipe_fryum | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/patchcore_wrn50 | 3.0 | 96 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/patchcore_wrn50/p3_r0.01 | 0.7 | 24 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/patchcore_wrn50/p3_r0.01/candle | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/patchcore_wrn50/p3_r0.01/capsules | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/patchcore_wrn50/p3_r0.01/cashew | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/patchcore_wrn50/p3_r0.01/chewinggum | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/patchcore_wrn50/p3_r0.01/fryum | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/patchcore_wrn50/p3_r0.01/macaroni1 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/patchcore_wrn50/p3_r0.01/macaroni2 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/patchcore_wrn50/p3_r0.01/pcb1 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/patchcore_wrn50/p3_r0.01/pcb2 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/patchcore_wrn50/p3_r0.01/pcb3 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/patchcore_wrn50/p3_r0.01/pcb4 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/patchcore_wrn50/p3_r0.01/pipe_fryum | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/patchcore_wrn50/p3_r0.1 | 0.7 | 24 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/patchcore_wrn50/p3_r0.1/candle | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/patchcore_wrn50/p3_r0.1/capsules | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/patchcore_wrn50/p3_r0.1/cashew | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/patchcore_wrn50/p3_r0.1/chewinggum | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/patchcore_wrn50/p3_r0.1/fryum | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/patchcore_wrn50/p3_r0.1/macaroni1 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/patchcore_wrn50/p3_r0.1/macaroni2 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/patchcore_wrn50/p3_r0.1/pcb1 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/patchcore_wrn50/p3_r0.1/pcb2 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/patchcore_wrn50/p3_r0.1/pcb3 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/patchcore_wrn50/p3_r0.1/pcb4 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/patchcore_wrn50/p3_r0.1/pipe_fryum | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/patchcore_wrn50/p5_r0.01 | 0.7 | 24 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/patchcore_wrn50/p5_r0.01/candle | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/patchcore_wrn50/p5_r0.01/capsules | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/patchcore_wrn50/p5_r0.01/cashew | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/patchcore_wrn50/p5_r0.01/chewinggum | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/patchcore_wrn50/p5_r0.01/fryum | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/patchcore_wrn50/p5_r0.01/macaroni1 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/patchcore_wrn50/p5_r0.01/macaroni2 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/patchcore_wrn50/p5_r0.01/pcb1 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/patchcore_wrn50/p5_r0.01/pcb2 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/patchcore_wrn50/p5_r0.01/pcb3 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/patchcore_wrn50/p5_r0.01/pcb4 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/patchcore_wrn50/p5_r0.01/pipe_fryum | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/patchcore_wrn50/p5_r0.1 | 0.7 | 24 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/patchcore_wrn50/p5_r0.1/candle | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/patchcore_wrn50/p5_r0.1/capsules | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/patchcore_wrn50/p5_r0.1/cashew | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/patchcore_wrn50/p5_r0.1/chewinggum | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/patchcore_wrn50/p5_r0.1/fryum | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/patchcore_wrn50/p5_r0.1/macaroni1 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/patchcore_wrn50/p5_r0.1/macaroni2 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/patchcore_wrn50/p5_r0.1/pcb1 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/patchcore_wrn50/p5_r0.1/pcb2 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/patchcore_wrn50/p5_r0.1/pcb3 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/patchcore_wrn50/p5_r0.1/pcb4 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/complete/patchcore_wrn50/p5_r0.1/pipe_fryum | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae | 7.1 | 264 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/padim | 1.1 | 72 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/padim/baseline | 0.4 | 24 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/padim/baseline/candle | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/padim/baseline/capsules | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/padim/baseline/cashew | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/padim/baseline/chewinggum | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/padim/baseline/fryum | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/padim/baseline/macaroni1 | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/padim/baseline/macaroni2 | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/padim/baseline/pcb1 | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/padim/baseline/pcb2 | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/padim/baseline/pcb3 | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/padim/baseline/pcb4 | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/padim/baseline/pipe_fryum | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/padim/dims200 | 0.4 | 24 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/padim/dims200/candle | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/padim/dims200/capsules | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/padim/dims200/cashew | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/padim/dims200/chewinggum | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/padim/dims200/fryum | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/padim/dims200/macaroni1 | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/padim/dims200/macaroni2 | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/padim/dims200/pcb1 | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/padim/dims200/pcb2 | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/padim/dims200/pcb3 | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/padim/dims200/pcb4 | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/padim/dims200/pipe_fryum | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/padim/wrn50_dims100 | 0.4 | 24 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/padim/wrn50_dims100/candle | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/padim/wrn50_dims100/capsules | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/padim/wrn50_dims100/cashew | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/padim/wrn50_dims100/chewinggum | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/padim/wrn50_dims100/fryum | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/padim/wrn50_dims100/macaroni1 | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/padim/wrn50_dims100/macaroni2 | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/padim/wrn50_dims100/pcb1 | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/padim/wrn50_dims100/pcb2 | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/padim/wrn50_dims100/pcb3 | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/padim/wrn50_dims100/pcb4 | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/padim/wrn50_dims100/pipe_fryum | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/patchcore_r18 | 3.0 | 96 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/patchcore_r18/p3_r0.01 | 0.7 | 24 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/patchcore_r18/p3_r0.01/candle | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/patchcore_r18/p3_r0.01/capsules | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/patchcore_r18/p3_r0.01/cashew | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/patchcore_r18/p3_r0.01/chewinggum | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/patchcore_r18/p3_r0.01/fryum | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/patchcore_r18/p3_r0.01/macaroni1 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/patchcore_r18/p3_r0.01/macaroni2 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/patchcore_r18/p3_r0.01/pcb1 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/patchcore_r18/p3_r0.01/pcb2 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/patchcore_r18/p3_r0.01/pcb3 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/patchcore_r18/p3_r0.01/pcb4 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/patchcore_r18/p3_r0.01/pipe_fryum | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/patchcore_r18/p3_r0.1 | 0.7 | 24 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/patchcore_r18/p3_r0.1/candle | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/patchcore_r18/p3_r0.1/capsules | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/patchcore_r18/p3_r0.1/cashew | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/patchcore_r18/p3_r0.1/chewinggum | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/patchcore_r18/p3_r0.1/fryum | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/patchcore_r18/p3_r0.1/macaroni1 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/patchcore_r18/p3_r0.1/macaroni2 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/patchcore_r18/p3_r0.1/pcb1 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/patchcore_r18/p3_r0.1/pcb2 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/patchcore_r18/p3_r0.1/pcb3 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/patchcore_r18/p3_r0.1/pcb4 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/patchcore_r18/p3_r0.1/pipe_fryum | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/patchcore_r18/p5_r0.01 | 0.7 | 24 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/patchcore_r18/p5_r0.01/candle | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/patchcore_r18/p5_r0.01/capsules | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/patchcore_r18/p5_r0.01/cashew | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/patchcore_r18/p5_r0.01/chewinggum | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/patchcore_r18/p5_r0.01/fryum | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/patchcore_r18/p5_r0.01/macaroni1 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/patchcore_r18/p5_r0.01/macaroni2 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/patchcore_r18/p5_r0.01/pcb1 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/patchcore_r18/p5_r0.01/pcb2 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/patchcore_r18/p5_r0.01/pcb3 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/patchcore_r18/p5_r0.01/pcb4 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/patchcore_r18/p5_r0.01/pipe_fryum | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/patchcore_r18/p5_r0.1 | 0.7 | 24 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/patchcore_r18/p5_r0.1/candle | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/patchcore_r18/p5_r0.1/capsules | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/patchcore_r18/p5_r0.1/cashew | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/patchcore_r18/p5_r0.1/chewinggum | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/patchcore_r18/p5_r0.1/fryum | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/patchcore_r18/p5_r0.1/macaroni1 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/patchcore_r18/p5_r0.1/macaroni2 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/patchcore_r18/p5_r0.1/pcb1 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/patchcore_r18/p5_r0.1/pcb2 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/patchcore_r18/p5_r0.1/pcb3 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/patchcore_r18/p5_r0.1/pcb4 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/patchcore_r18/p5_r0.1/pipe_fryum | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/patchcore_wrn50 | 3.0 | 96 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/patchcore_wrn50/p3_r0.01 | 0.7 | 24 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/patchcore_wrn50/p3_r0.01/candle | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/patchcore_wrn50/p3_r0.01/capsules | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/patchcore_wrn50/p3_r0.01/cashew | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/patchcore_wrn50/p3_r0.01/chewinggum | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/patchcore_wrn50/p3_r0.01/fryum | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/patchcore_wrn50/p3_r0.01/macaroni1 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/patchcore_wrn50/p3_r0.01/macaroni2 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/patchcore_wrn50/p3_r0.01/pcb1 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/patchcore_wrn50/p3_r0.01/pcb2 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/patchcore_wrn50/p3_r0.01/pcb3 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/patchcore_wrn50/p3_r0.01/pcb4 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/patchcore_wrn50/p3_r0.01/pipe_fryum | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/patchcore_wrn50/p3_r0.1 | 0.7 | 24 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/patchcore_wrn50/p3_r0.1/candle | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/patchcore_wrn50/p3_r0.1/capsules | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/patchcore_wrn50/p3_r0.1/cashew | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/patchcore_wrn50/p3_r0.1/chewinggum | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/patchcore_wrn50/p3_r0.1/fryum | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/patchcore_wrn50/p3_r0.1/macaroni1 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/patchcore_wrn50/p3_r0.1/macaroni2 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/patchcore_wrn50/p3_r0.1/pcb1 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/patchcore_wrn50/p3_r0.1/pcb2 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/patchcore_wrn50/p3_r0.1/pcb3 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/patchcore_wrn50/p3_r0.1/pcb4 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/patchcore_wrn50/p3_r0.1/pipe_fryum | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/patchcore_wrn50/p5_r0.01 | 0.7 | 24 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/patchcore_wrn50/p5_r0.01/candle | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/patchcore_wrn50/p5_r0.01/capsules | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/patchcore_wrn50/p5_r0.01/cashew | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/patchcore_wrn50/p5_r0.01/chewinggum | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/patchcore_wrn50/p5_r0.01/fryum | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/patchcore_wrn50/p5_r0.01/macaroni1 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/patchcore_wrn50/p5_r0.01/macaroni2 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/patchcore_wrn50/p5_r0.01/pcb1 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/patchcore_wrn50/p5_r0.01/pcb2 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/patchcore_wrn50/p5_r0.01/pcb3 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/patchcore_wrn50/p5_r0.01/pcb4 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/patchcore_wrn50/p5_r0.01/pipe_fryum | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/patchcore_wrn50/p5_r0.1 | 0.7 | 24 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/patchcore_wrn50/p5_r0.1/candle | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/patchcore_wrn50/p5_r0.1/capsules | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/patchcore_wrn50/p5_r0.1/cashew | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/patchcore_wrn50/p5_r0.1/chewinggum | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/patchcore_wrn50/p5_r0.1/fryum | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/patchcore_wrn50/p5_r0.1/macaroni1 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/patchcore_wrn50/p5_r0.1/macaroni2 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/patchcore_wrn50/p5_r0.1/pcb1 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/patchcore_wrn50/p5_r0.1/pcb2 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/patchcore_wrn50/p5_r0.1/pcb3 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/patchcore_wrn50/p5_r0.1/pcb4 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/no_cae/patchcore_wrn50/p5_r0.1/pipe_fryum | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/subset | 1.2 | 48 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/subset/cae | 0.1 | 4 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/subset/cae/baseline | 0.1 | 4 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/subset/cae/baseline/pcb3 | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/subset/cae/baseline/pipe_fryum | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/subset/padim | 0.2 | 12 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/subset/padim/baseline | 0.1 | 4 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/subset/padim/baseline/pcb3 | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/subset/padim/baseline/pipe_fryum | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/subset/padim/dims200 | 0.1 | 4 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/subset/padim/dims200/pcb3 | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/subset/padim/dims200/pipe_fryum | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/subset/padim/wrn50_dims100 | 0.1 | 4 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/subset/padim/wrn50_dims100/pcb3 | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/subset/padim/wrn50_dims100/pipe_fryum | <0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/subset/patchcore_r18 | 0.5 | 16 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/subset/patchcore_r18/p3_r0.01 | 0.1 | 4 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/subset/patchcore_r18/p3_r0.01/pcb3 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/subset/patchcore_r18/p3_r0.01/pipe_fryum | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/subset/patchcore_r18/p3_r0.1 | 0.1 | 4 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/subset/patchcore_r18/p3_r0.1/pcb3 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/subset/patchcore_r18/p3_r0.1/pipe_fryum | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/subset/patchcore_r18/p5_r0.01 | 0.1 | 4 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/subset/patchcore_r18/p5_r0.01/pcb3 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/subset/patchcore_r18/p5_r0.01/pipe_fryum | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/subset/patchcore_r18/p5_r0.1 | 0.1 | 4 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/subset/patchcore_r18/p5_r0.1/pcb3 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/subset/patchcore_r18/p5_r0.1/pipe_fryum | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/subset/patchcore_wrn50 | 0.5 | 16 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/subset/patchcore_wrn50/p3_r0.01 | 0.1 | 4 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/subset/patchcore_wrn50/p3_r0.01/pcb3 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/subset/patchcore_wrn50/p3_r0.01/pipe_fryum | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/subset/patchcore_wrn50/p3_r0.1 | 0.1 | 4 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/subset/patchcore_wrn50/p3_r0.1/pcb3 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/subset/patchcore_wrn50/p3_r0.1/pipe_fryum | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/subset/patchcore_wrn50/p5_r0.01 | 0.1 | 4 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/subset/patchcore_wrn50/p5_r0.01/pcb3 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/subset/patchcore_wrn50/p5_r0.01/pipe_fryum | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/subset/patchcore_wrn50/p5_r0.1 | 0.1 | 4 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/subset/patchcore_wrn50/p5_r0.1/pcb3 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v2_results/subset/patchcore_wrn50/p5_r0.1/pipe_fryum | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v3_results | 3.0 | 96 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v3_results/patchcore_wrn50 | 3.0 | 96 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v3_results/patchcore_wrn50/p3_r0.01 | 0.7 | 24 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v3_results/patchcore_wrn50/p3_r0.01/candle | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v3_results/patchcore_wrn50/p3_r0.01/capsules | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v3_results/patchcore_wrn50/p3_r0.01/cashew | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v3_results/patchcore_wrn50/p3_r0.01/chewinggum | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v3_results/patchcore_wrn50/p3_r0.01/fryum | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v3_results/patchcore_wrn50/p3_r0.01/macaroni1 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v3_results/patchcore_wrn50/p3_r0.01/macaroni2 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v3_results/patchcore_wrn50/p3_r0.01/pcb1 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v3_results/patchcore_wrn50/p3_r0.01/pcb2 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v3_results/patchcore_wrn50/p3_r0.01/pcb3 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v3_results/patchcore_wrn50/p3_r0.01/pcb4 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v3_results/patchcore_wrn50/p3_r0.01/pipe_fryum | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v3_results/patchcore_wrn50/p3_r0.1 | 0.7 | 24 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v3_results/patchcore_wrn50/p3_r0.1/candle | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v3_results/patchcore_wrn50/p3_r0.1/capsules | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v3_results/patchcore_wrn50/p3_r0.1/cashew | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v3_results/patchcore_wrn50/p3_r0.1/chewinggum | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v3_results/patchcore_wrn50/p3_r0.1/fryum | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v3_results/patchcore_wrn50/p3_r0.1/macaroni1 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v3_results/patchcore_wrn50/p3_r0.1/macaroni2 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v3_results/patchcore_wrn50/p3_r0.1/pcb1 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v3_results/patchcore_wrn50/p3_r0.1/pcb2 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v3_results/patchcore_wrn50/p3_r0.1/pcb3 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v3_results/patchcore_wrn50/p3_r0.1/pcb4 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v3_results/patchcore_wrn50/p3_r0.1/pipe_fryum | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v3_results/patchcore_wrn50/p5_r0.01 | 0.7 | 24 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v3_results/patchcore_wrn50/p5_r0.01/candle | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v3_results/patchcore_wrn50/p5_r0.01/capsules | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v3_results/patchcore_wrn50/p5_r0.01/cashew | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v3_results/patchcore_wrn50/p5_r0.01/chewinggum | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v3_results/patchcore_wrn50/p5_r0.01/fryum | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v3_results/patchcore_wrn50/p5_r0.01/macaroni1 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v3_results/patchcore_wrn50/p5_r0.01/macaroni2 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v3_results/patchcore_wrn50/p5_r0.01/pcb1 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v3_results/patchcore_wrn50/p5_r0.01/pcb2 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v3_results/patchcore_wrn50/p5_r0.01/pcb3 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v3_results/patchcore_wrn50/p5_r0.01/pcb4 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v3_results/patchcore_wrn50/p5_r0.01/pipe_fryum | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v3_results/patchcore_wrn50/p5_r0.1 | 0.7 | 24 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v3_results/patchcore_wrn50/p5_r0.1/candle | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v3_results/patchcore_wrn50/p5_r0.1/capsules | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v3_results/patchcore_wrn50/p5_r0.1/cashew | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v3_results/patchcore_wrn50/p5_r0.1/chewinggum | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v3_results/patchcore_wrn50/p5_r0.1/fryum | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v3_results/patchcore_wrn50/p5_r0.1/macaroni1 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v3_results/patchcore_wrn50/p5_r0.1/macaroni2 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v3_results/patchcore_wrn50/p5_r0.1/pcb1 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v3_results/patchcore_wrn50/p5_r0.1/pcb2 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v3_results/patchcore_wrn50/p5_r0.1/pcb3 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v3_results/patchcore_wrn50/p5_r0.1/pcb4 | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/checks/verify-validation_selection/v3_results/patchcore_wrn50/p5_r0.1/pipe_fryum | 0.1 | 2 | .npz, .json | historical (review evidence) |
| session_2026-12-20/stage3_review/scripts | <0.1 | 3 | .py | historical evidence |
| spot-diff | 6.7 | 46 | .pack, .png, .csv | reproducible (re-clone) |
| spot-diff/.git | 2.5 | 32 | .pack, .sample, .idx | reproducible (re-clone) |
| spot-diff/.git/hooks | <0.1 | 14 | .sample | reproducible (re-clone) |
| spot-diff/.git/info | <0.1 | 1 | exclude | reproducible (re-clone) |
| spot-diff/.git/logs | <0.1 | 3 | HEAD, main | reproducible (re-clone) |
| spot-diff/.git/logs/refs | <0.1 | 2 | HEAD, main | reproducible (re-clone) |
| spot-diff/.git/logs/refs/heads | <0.1 | 1 | main | reproducible (re-clone) |
| spot-diff/.git/logs/refs/remotes | <0.1 | 1 | HEAD | reproducible (re-clone) |
| spot-diff/.git/logs/refs/remotes/origin | <0.1 | 1 | HEAD | reproducible (re-clone) |
| spot-diff/.git/objects | 2.4 | 4 | .pack, .idx, 258352528be0079e19c9c585dab8964f488fad | reproducible (re-clone) |
| spot-diff/.git/objects/26 | <0.1 | 1 | 258352528be0079e19c9c585dab8964f488fad | reproducible (re-clone) |
| spot-diff/.git/objects/info | 0 | 0 | - | reproducible (re-clone) |
| spot-diff/.git/objects/pack | 2.4 | 3 | .pack, .idx, .rev | reproducible (re-clone) |
| spot-diff/.git/refs | <0.1 | 2 | main, HEAD | reproducible (re-clone) |
| spot-diff/.git/refs/heads | <0.1 | 1 | main | reproducible (re-clone) |
| spot-diff/.git/refs/remotes | <0.1 | 1 | HEAD | reproducible (re-clone) |
| spot-diff/.git/refs/remotes/origin | <0.1 | 1 | HEAD | reproducible (re-clone) |
| spot-diff/.git/refs/tags | 0 | 0 | - | reproducible (re-clone) |
| spot-diff/figures | 2.3 | 1 | .png | reproducible (re-clone) |
| spot-diff/split_csv | 1.9 | 3 | .csv | reproducible (re-clone) |
| spot-diff/utils | <0.1 | 3 | .py | reproducible (re-clone) |
| src | 0.2 | 23 | .py | essential |
| src/methods | <0.1 | 4 | .py | essential |
| tests | <0.1 | 11 | .py | essential |
| VisA | 1,831.6 | 12,037 | .jpg, .png, .csv | essential |
| VisA/candle | 122.4 | 1,201 | .jpg, .png, .csv | essential |
| VisA/candle/Data | 122.3 | 1,200 | .jpg, .png | essential |
| VisA/candle/Data/Images | 122.1 | 1,100 | .jpg | essential |
| VisA/candle/Data/Images/Anomaly | 10.9 | 100 | .jpg | essential |
| VisA/candle/Data/Images/Normal | 111.2 | 1,000 | .jpg | essential |
| VisA/candle/Data/Masks | 0.2 | 100 | .png | essential |
| VisA/candle/Data/Masks/Anomaly | 0.2 | 100 | .png | essential |
| VisA/capsules | 164.0 | 803 | .jpg, .png, .csv | essential |
| VisA/capsules/Data | 164.0 | 802 | .jpg, .png | essential |
| VisA/capsules/Data/Images | 163.8 | 702 | .jpg | essential |
| VisA/capsules/Data/Images/Anomaly | 23.7 | 100 | .jpg | essential |
| VisA/capsules/Data/Images/Normal | 140.1 | 602 | .jpg | essential |
| VisA/capsules/Data/Masks | 0.2 | 100 | .png | essential |
| VisA/capsules/Data/Masks/Anomaly | 0.2 | 100 | .png | essential |
| VisA/cashew | 175.0 | 701 | .jpg, .png, .csv | essential |
| VisA/cashew/Data | 175.0 | 700 | .jpg, .png | essential |
| VisA/cashew/Data/Images | 174.8 | 600 | .jpg | essential |
| VisA/cashew/Data/Images/Anomaly | 31.9 | 100 | .jpg | essential |
| VisA/cashew/Data/Images/Normal | 142.8 | 500 | .jpg | essential |
| VisA/cashew/Data/Masks | 0.2 | 100 | .png | essential |
| VisA/cashew/Data/Masks/Anomaly | 0.2 | 100 | .png | essential |
| VisA/chewinggum | 80.3 | 704 | .jpg, .png, .csv | essential |
| VisA/chewinggum/Data | 80.3 | 703 | .jpg, .png | essential |
| VisA/chewinggum/Data/Images | 80.0 | 603 | .jpg | essential |
| VisA/chewinggum/Data/Images/Anomaly | 13.5 | 100 | .jpg | essential |
| VisA/chewinggum/Data/Images/Normal | 66.5 | 503 | .jpg | essential |
| VisA/chewinggum/Data/Masks | 0.2 | 100 | .png | essential |
| VisA/chewinggum/Data/Masks/Anomaly | 0.2 | 100 | .png | essential |
| VisA/fryum | 80.8 | 701 | .jpg, .png, .csv | essential |
| VisA/fryum/Data | 80.7 | 700 | .jpg, .png | essential |
| VisA/fryum/Data/Images | 80.4 | 600 | .jpg | essential |
| VisA/fryum/Data/Images/Anomaly | 13.6 | 100 | .jpg | essential |
| VisA/fryum/Data/Images/Normal | 66.8 | 500 | .jpg | essential |
| VisA/fryum/Data/Masks | 0.3 | 100 | .png | essential |
| VisA/fryum/Data/Masks/Anomaly | 0.3 | 100 | .png | essential |
| VisA/macaroni1 | 122.1 | 1,201 | .jpg, .png, .csv | essential |
| VisA/macaroni1/Data | 122.0 | 1,200 | .jpg, .png | essential |
| VisA/macaroni1/Data/Images | 121.8 | 1,100 | .jpg | essential |
| VisA/macaroni1/Data/Images/Anomaly | 11.8 | 100 | .jpg | essential |
| VisA/macaroni1/Data/Images/Normal | 110.1 | 1,000 | .jpg | essential |
| VisA/macaroni1/Data/Masks | 0.2 | 100 | .png | essential |
| VisA/macaroni1/Data/Masks/Anomaly | 0.2 | 100 | .png | essential |
| VisA/macaroni2 | 115.7 | 1,201 | .jpg, .png, .csv | essential |
| VisA/macaroni2/Data | 115.7 | 1,200 | .jpg, .png | essential |
| VisA/macaroni2/Data/Images | 115.5 | 1,100 | .jpg | essential |
| VisA/macaroni2/Data/Images/Anomaly | 10.5 | 100 | .jpg | essential |
| VisA/macaroni2/Data/Images/Normal | 105.0 | 1,000 | .jpg | essential |
| VisA/macaroni2/Data/Masks | 0.2 | 100 | .png | essential |
| VisA/macaroni2/Data/Masks/Anomaly | 0.2 | 100 | .png | essential |
| VisA/pcb1 | 283.2 | 1,205 | .jpg, .png, .csv | essential |
| VisA/pcb1/Data | 283.2 | 1,204 | .jpg, .png | essential |
| VisA/pcb1/Data/Images | 283.0 | 1,104 | .jpg | essential |
| VisA/pcb1/Data/Images/Anomaly | 24.8 | 100 | .jpg | essential |
| VisA/pcb1/Data/Images/Normal | 258.1 | 1,004 | .jpg | essential |
| VisA/pcb1/Data/Masks | 0.2 | 100 | .png | essential |
| VisA/pcb1/Data/Masks/Anomaly | 0.2 | 100 | .png | essential |
| VisA/pcb2 | 261.2 | 1,202 | .jpg, .png, .csv | essential |
| VisA/pcb2/Data | 261.1 | 1,201 | .jpg, .png | essential |
| VisA/pcb2/Data/Images | 260.9 | 1,101 | .jpg | essential |
| VisA/pcb2/Data/Images/Anomaly | 24.9 | 100 | .jpg | essential |
| VisA/pcb2/Data/Images/Normal | 236.0 | 1,001 | .jpg | essential |
| VisA/pcb2/Data/Masks | 0.2 | 100 | .png | essential |
| VisA/pcb2/Data/Masks/Anomaly | 0.2 | 100 | .png | essential |
| VisA/pcb3 | 147.2 | 1,207 | .jpg, .png, .csv | essential |
| VisA/pcb3/Data | 147.2 | 1,206 | .jpg, .png | essential |
| VisA/pcb3/Data/Images | 147.0 | 1,106 | .jpg | essential |
| VisA/pcb3/Data/Images/Anomaly | 13.4 | 100 | .jpg | essential |
| VisA/pcb3/Data/Images/Normal | 133.6 | 1,006 | .jpg | essential |
| VisA/pcb3/Data/Masks | 0.2 | 100 | .png | essential |
| VisA/pcb3/Data/Masks/Anomaly | 0.2 | 100 | .png | essential |
| VisA/pcb4 | 224.3 | 1,206 | .jpg, .png, .csv | essential |
| VisA/pcb4/Data | 224.3 | 1,205 | .jpg, .png | essential |
| VisA/pcb4/Data/Images | 224.0 | 1,105 | .jpg | essential |
| VisA/pcb4/Data/Images/Anomaly | 21.7 | 100 | .jpg | essential |
| VisA/pcb4/Data/Images/Normal | 202.3 | 1,005 | .jpg | essential |
| VisA/pcb4/Data/Masks | 0.3 | 100 | .png | essential |
| VisA/pcb4/Data/Masks/Anomaly | 0.3 | 100 | .png | essential |
| VisA/pipe_fryum | 53.5 | 701 | .jpg, .png, .csv | essential |
| VisA/pipe_fryum/Data | 53.5 | 700 | .jpg, .png | essential |
| VisA/pipe_fryum/Data/Images | 53.2 | 600 | .jpg | essential |
| VisA/pipe_fryum/Data/Images/Anomaly | 9.2 | 100 | .jpg | essential |
| VisA/pipe_fryum/Data/Images/Normal | 44.0 | 500 | .jpg | essential |
| VisA/pipe_fryum/Data/Masks | 0.2 | 100 | .png | essential |
| VisA/pipe_fryum/Data/Masks/Anomaly | 0.2 | 100 | .png | essential |
| VisA/split_csv | 1.9 | 3 | .csv | essential |
| ARCHIVE | 1,089.6 | 7 | .pt, .sha256 | historical evidence (only copy) |
| ARCHIVE/checkpoints | 1,089.6 | 6 | .pt | historical evidence (only copy) |
| ARCHIVE/checkpoints/cae | 42.0 | 2 | .pt | historical evidence (only copy) |
| ARCHIVE/checkpoints/padim | 315.6 | 2 | .pt | historical evidence (only copy) |
| ARCHIVE/checkpoints/patchcore_wrn50 | 732.0 | 2 | .pt | historical evidence (only copy) |
