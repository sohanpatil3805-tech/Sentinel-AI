# Storage audit: VisA industrial anomaly detection project

- **Date:** 2026-12-20, about 15:08–15:50 IST.
- **Scope:** the project, the archive, the shared Python environment, and user-level caches related to the work.
- **Units:** MB means MiB (as `du -sm` reports) unless bytes are given.
- **Companion file:** `reports/CLEANUP_MANIFEST.md` lists every deletion and the integrity results.

## 1. Summary

| Item | Before | After |
|---|---|---|
| Project folder `D:\Industrial-Anomaly-Detection` | 9,936 MB | 9,943 MB: −0.3 MB of bytecode caches deleted, +7.7 MB of temp-only records preserved |
| Archive `D:\Industrial-Anomaly-Detection-Archive` | 1,090 MB | 1,090 MB (untouched) |
| Shared environment `D:\venvs\visa-patchcore` | 4,600 MB | 4,600 MB (preserved as instructed) |
| Free space on **C:** | 51,917 MB | **59,732 MB (+7,815 MB)** |
| Free space on D: | 64,790 MB | 56,966 MB: see the note below |

**Recovered:** 8,029,767,413 bytes (**7.48 GiB / 8.03 GB**), almost all on C:. The project itself is small on disk; the recoverable space was in caches and temporary files on C:.

**Note on D: free space.** It fell by about 7.8 GB during the audit, before any deletion. This was **not caused by the audit**: the audit wrote 7.7 MB to D:. Large files were copied into `D:\Hackathons` between 15:03 and 15:13; their modification times are older than their creation times. That folder is outside the scope of this task and was not touched.

## 2. Where the space is (before cleanup)

### 2.1 Project folder (9,936 MB)

| Folder | MB | Contents | Verdict |
|---|---|---|---|
| `cache/visa_256/` | 2,166 | decoded stage-4 images (train and test) and test masks | keep; rebuildable, but part of the stage-4 freeze (`results_final/cache_visa_256.sha256`) |
| `cache/train_only/` | 1,625 | decoded stage-3 training images | keep; rebuildable, listed as preserve in the handoff |
| `cache/proxy_256/` | 649 | stage-3 synthetic-defect proxy sets | keep; stage-3 evaluation data |
| `VisA/` | 1,858 | official dataset | keep |
| `checkpoints/validation/` | 1,170 | the 12 frozen stage-3 models | keep |
| `checkpoints/final/` | 1,170 | their verified copies used by stage 4 | keep (byte-identical to the above) |
| `checkpoints/patchcore_r18/` | 184 | trial models (pcb3, pipe_fryum) | keep |
| `results_final/` | 553 | stage-4 outputs, including anomaly maps (read-only) | keep |
| `results/` | 445 | pre-protocol trial results | keep |
| `session_2026-12-20/` | 59 | review records and checks | keep |
| `results_validation/` | 29 | stage-3 results and audit | keep |
| `code_snapshots/` | 18 | stage 3, 4 and 5 code snapshots, test records | keep |
| `spot-diff/` | 7 | upstream VisA repository clone | keep |
| `protocol/`, `reports/`, `results_final_analysis/`, `src/`, `tests/`, `portable_patchcore_pkg(.zip)`, scripts | < 12 together | — | keep |
| `__pycache__/` (3 folders) | 0.26 | Python bytecode | **deleted** |

### 2.2 Largest files

| MB | File |
|---|---|
| 489 | archive `checkpoints/patchcore_wrn50/pcb3.pt` |
| 243 | archive `checkpoints/patchcore_wrn50/pipe_fryum.pt` |
| 206–207 (7 files) | `cache/visa_256/{pcb1–4, macaroni1–2, candle}/images.npy` |
| 169–170 (7 files) | `cache/train_only/visa_256/{pcb1–4, macaroni1–2, candle}/images.npy` |
| 158 (2 files) | archive `checkpoints/padim/{pcb3, pipe_fryum}.pt` |
| 132 | `cache/visa_256/capsules/images.npy` |
| 122 (several) | `checkpoints/{validation, final, patchcore_r18}/…/pcb*.pt` |

### 2.3 Duplicates (SHA-256; files over 1 MB in the project and archive, excluding VisA)

155 files were hashed. 15 groups are byte-identical, with 1,260 MB of redundant copies. **None was deleted.**

| Group | Redundant MB | Why it is kept |
|---|---|---|
| 12 pairs: `checkpoints/final/patchcore_r18/*.pt` = `checkpoints/validation/…/*.pt` | 1,170 | both are explicitly preserved: the frozen originals and the stage-4 copies |
| `results/patchcore_r18/{pcb3, pipe_fryum}/maps_default.npy` = `results_final/…` | 88 | separate experiment records. Observation: the trial's and stage 4's anomaly maps for these two categories are byte-identical, although the models were fitted separately |
| a tiny scratch proxy pair in the stage-3 review checks | 3.4 | review evidence |

### 2.4 Environments and caches

| Location | MB | Verdict |
|---|---|---|
| `D:\venvs\visa-patchcore` (torch 4,219) | 4,600 | preserve (instructed) |
| pip cache `%LOCALAPPDATA%\pip\cache` | 2,853 | **deleted** (re-downloadable) |
| user temp `%TEMP%` (967 entries) | ≈5,970 before cleanup | **partly deleted:** ≈5,000 MB. Rest listed in §4 |
| — of which 4 unpacked copies of the `openai.chatgpt` VS Code extension | 4,261 | **deleted** |
| — `pytest-of-sohan` | 192 | **deleted** |
| — session scratchpad smoke-test runs | 353 | **deleted** |
| torch hub weights `%USERPROFILE%\.cache\torch` | 177 | keep: ResNet18 is needed to rerun stages 3–5; WRN50 is listed in §4 |
| NVIDIA DXCache | 1,613 | keep: shared graphics shader cache, not project-related (§4) |
| NVIDIA ComputeCache, GLCache, Keras | < 1 each | keep |
| Hugging Face cache | none found | — |
| Claude Code transcripts for this project | 76 | keep (session record) |

No mypy, ruff, pytest-cache, `.pyc` outside `__pycache__`, editor temp files or partial downloads were found in the project. The only other stray file is `spot-diff/.DS_Store`, which the upstream git repository tracks, so it was kept.

## 3. Files that must be preserved (all verified intact)

- **Results:** `results_validation/` (including the audit), `results_final/`, `results_final_analysis/`, `results/` (trial).
- **Models:** `checkpoints/validation/`, `checkpoints/final/`, `checkpoints/patchcore_r18/`, and the archive's 6 trial checkpoints.
- **Data:** `VisA/` (complete) and the caches listed as keep in §2.1.
- **Documentation:** `reports/`, `protocol/` (all 5 versions and amendments 1–4), `HANDOFF_ANTIGRAVITY.md`, `session_2026-12-20/`.
- **Reproducibility:** `code_snapshots/`, `src/`, `tests/`, `run*.py`, `requirements*.txt`, `portable_patchcore_pkg(.zip)`, the archive and the shared environment.

## 4. Further savings that need your approval

| Candidate | MB | Drive | What deleting it would mean |
|---|---|---|---|
| `cache/visa_256/` | 2,166 | D: | rebuildable from VisA with `src.data.ensure_cache`; the stage-4 cache manifest cannot be checked until it is rebuilt |
| `cache/train_only/` | 1,625 | D: | rebuildable from VisA (training images only); needed to rerun stage 3 |
| NVIDIA DXCache | 1,613 | C: | rebuilds automatically; games and apps recompile shaders once. Windows Disk Cleanup → "DirectX Shader Cache" |
| `%TEMP%\Diagnostics` (October) | 364 | C: | app diagnostics of unknown owner |
| `%TEMP%\vscode-stable-user-x64` | 250 | C: | an installer for commit `5333c1dd…`, which is already installed |
| `%TEMP%\npm-fresh-cache` | 234 | C: | npm download cache of another tool |
| `%TEMP%\antigravity-stable-user-x64` | 190 | C: | Antigravity updater download |
| torch hub `wide_resnet50_2` weights | 132 | C: | needed only to reproduce the trial's WRN50 results; re-downloadable |
| `checkpoints/final/` copies | 1,170 | D: | **not recommended:** you asked to preserve them; they are duplicates of the frozen originals |

Not inspected: the Recycle Bin and other projects' folders (including `D:\Hackathons`).

## 5. Second pass (approved by the user, 2026-12-20)

Deleted: `cache/visa_256/` (2,166 MB), `cache/train_only/` (1,625 MB) and the NVIDIA shader cache (1,613 MB), 5.28 GiB in all. Total recovered over both passes: **12.76 GiB**. The verdicts for these three in §2 and §4 are superseded; details and rebuild commands are in `CLEANUP_MANIFEST.md`.

Remaining candidates that still need approval: temp-folder items (about 1.0 GB), the WRN50 torch weights (132 MB), and the duplicate checkpoint copies (not recommended).
