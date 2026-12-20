# Cleanup manifest (2026-12-20)

**12 deletions, 8,029,767,413 bytes (7.48 GiB / 8.03 GB).** Every item was a cache or temporary file that is re-created automatically, re-downloadable or re-runnable. No research result, model, checkpoint, dataset, protocol, report, snapshot, archive or environment file was deleted.

## Deleted items

| # | Path | Bytes | Reproducible | Why it was disposable |
|---|---|---|---|---|
| 1 | `D:/Industrial-Anomaly-Detection/__pycache__` | 15,523 | yes | Python bytecode cache (1 .pyc files only); regenerated on import |
| 2 | `D:/Industrial-Anomaly-Detection/src/__pycache__` | 220,584 | yes | Python bytecode cache (18 .pyc files only); regenerated on import |
| 3 | `D:/Industrial-Anomaly-Detection/src/methods/__pycache__` | 21,183 | yes | Python bytecode cache (2 .pyc files only); regenerated on import |
| 4 | `C:/Users/sohan/AppData/Local/pip/cache` | 2,990,319,207 | yes (re-download) | pip download cache (338 files: HTTP-cached package pages and wheels, mainly the torch cu128 wheel); re-downloadable from PyPI/PyTorch index; installed environment unaffected; removed with 'pip cache purge' |
| 5 | `C:/Users/sohan/AppData/Local/Temp/pytest-of-sohan` | 201,615,776 | yes | pytest tmp_path base directory (277 files from unit-test runs on synthetic data; pytest keeps only its last runs and recreates it) |
| 6 | `C:/Users/sohan/AppData/Local/Temp/torchinductor_sohan` | 0 | yes | empty PyTorch inductor compile-cache directory; recreated on demand |
| 7 | `C:/Users/sohan/AppData/Local/Temp/P12fgk1D` | 1,309,542,928 | yes (Marketplace) | abandoned unpacked VSIX of openai.chatgpt 26.1215.41732 (18381 files); extension not installed (marked obsolete), no process or registry reference |
| 8 | `C:/Users/sohan/AppData/Local/Temp/H7QIgG91` | 1,309,500,687 | yes (Marketplace) | abandoned unpacked VSIX of openai.chatgpt 26.1215.40051 (18379 files); same checks |
| 9 | `C:/Users/sohan/AppData/Local/Temp/4FzQZe3c` | 1,270,031,529 | yes (Marketplace) | abandoned unpacked VSIX of openai.chatgpt 26.1209.41427 (18038 files); same checks |
| 10 | `C:/Users/sohan/AppData/Local/Temp/4Web030P` | 578,684,728 | yes (Marketplace) | partial unpack of the same extension (12379 files: webview bundles, empty bin, no manifest); same checks |
| 11 | `C:/Users/sohan/AppData/Local/Temp/claude/s/455225089757/scratchpad/smoke` | 62,378,449 | yes (rerun a smoke test) | development smoke-test run of the trial pipeline in the session scratchpad (7 files: short-run CAE checkpoint and results for pipe_fryum); not part of any trial or stage record; not referenced by the project |
| 12 | `C:/Users/sohan/AppData/Local/Temp/claude/s/455225089757/scratchpad/smoke2` | 307,436,819 | yes (rerun a smoke test) | second development smoke-test run (19 files: short-run CAE and PaDiM checkpoints, results, figure); same checks |
| | **Total** | **8,029,767,413** | | |

## How the deletions were made

- **One path at a time:** each was checked first (contents listed; references, processes and junctions checked for the temp folders).
- **pip:** removed with pip's own `pip cache purge`.
- **A blocked command:** Claude Code's built-in safety check refused one `rm` for the two smoke-test folders, because the paths were built from shell variables. It was re-issued with literal absolute paths, as the check asked.
- **The VS Code extension folders:** they were not installed anywhere, `openai.chatgpt` is marked obsolete in VS Code, and no process or extension registry referred to them. If you install the extension again, VS Code downloads it fresh.

## Preserved instead of deleted (temp-only records copied into the project)

`session_2026-12-20/scratch_preserved/` (7.7 MB): the trial-era review check scripts (cited by path in the review records), the scripts that applied amendments 2 and 4, the snapshot builder, the final report template, and the foreground-rule previews behind amendment 2. All copies were byte-compared with their originals; the originals were left in place.

## Integrity verification after cleanup

A SHA-256 baseline of every file (14,074 project files including VisA, and 7 archive files) was taken before anything was deleted. The first run of the checks reported false failures because one check changed the working directory for the rest; rerun with each check isolated, all passed:

| Result | Check |
|---|---|
| PASS | project baseline: all 14,074 pre-cleanup files (incl. VisA) byte-identical |
| PASS | archive: all 7 files byte-identical |
| PASS | archive checkpoint manifest (6 trial checkpoints) |
| PASS | 12 frozen stage-3 checkpoints = protocol/stage4_frozen_checkpoints.sha256 |
| PASS | 12 checkpoints/final copies = frozen hashes |
| PASS | protocol/protocol_v1_frozen_2026-12-20.json = recorded hash |
| PASS | protocol/protocol_v2_amendment1_2026-12-20.json = recorded hash |
| PASS | protocol/protocol_v3_amendment2_2026-12-20.json = recorded hash |
| PASS | protocol/protocol_v4_amendment3_2026-12-20.json = recorded hash |
| PASS | binding protocol.json = protocol.sha256 (ca80b34f...) |
| PASS | stage-4 results_final/ (93 files) = manifest |
| PASS | stage-4 test cache cache/visa_256 (36 files) = manifest |
| PASS | stage-5 results_final_analysis/ (18 files) = manifest |
| PASS | results_final manifest hash c0b0d87d... |
| PASS | results_final_analysis manifest hash 29d4b200... |
| PASS | final report hash c084941f... |
| PASS | code snapshot stage3 16e1d287... |
| PASS | code snapshot stage4 cf76a473... |
| PASS | code snapshot stage5 b672e25b... |
| PASS | read-only flags intact on results_final, results_final_analysis, cache/visa_256 |
| PASS | source-code fingerprint unchanged (643257de...) |
| PASS | no project __pycache__ recreated |

No training, inference, model loading or evaluation was run.

## Disk space

| Drive | Before | After | Change |
|---|---|---|---|
| C: free | 51,917 MB | 59,732 MB | **+7,815 MB** |
| D: free | 64,790 MB | 56,966 MB | −7,824 MB, from files copied into `D:\Hackathons` at 15:03–15:13 (not part of this task) |
| Project folder | 9,936 MB | 9,943 MB | +7 MB (preserved copies) minus 0.3 MB of bytecode |

Savings that need approval are listed in `reports/STORAGE_AUDIT.md` §4.

## Second pass: approved by the user

Approval (verbatim): "delete cache/visa_256, cache/train_only and the NVIDIA shader cache".

| # | Path | Bytes | Files | Reproducible | What it was |
|---|---|---|---|---|---|
| 13 | `D:/Industrial-Anomaly-Detection/cache/visa_256` | 2,270,682,592 | 36 | yes: `run.py --prepare <category>`; hashes in `results_final/cache_visa_256.sha256` | decoded images and test masks used by stage 4 |
| 14 | `D:/Industrial-Anomaly-Detection/cache/train_only` | 1,703,586,362 | 36 | yes: `run_validation.py --prepare <category>`; hashes in `reports/cache_train_only_deleted.sha256` | decoded training images used by stage 3 |
| 15 | `C:/Users/sohan/AppData/Local/NVIDIA/DXCache/*.nvph` | 1,691,693,056 | 196 | yes: the driver rebuilds it | NVIDIA graphics shader cache (folder kept) |
| | **Second-pass total** | **5,665,962,010** | | | 5.28 GiB |
| | **Both passes** | **13,695,729,423** | | | **12.76 GiB / 13.70 GB** |

- **Before deleting:** `cache/visa_256/` matched its stage-4 hash manifest; hashes of `cache/train_only/` were saved first; no junctions; no Python process running.
- **Shader cache:** all 196 files deleted, none locked.
- **Rebuilds:** not run. With the same library versions they should reproduce the recorded hashes.
- **Effect:** `results_final/cache_visa_256.sha256` can be checked only after a rebuild; `reports/FINAL_REPORT.md` §9 still lists the cache, which was accurate when it was written.
- **Disk:** D: free 56,966 → 60,756 MB; C: free 59,732 → 61,345 MB.
