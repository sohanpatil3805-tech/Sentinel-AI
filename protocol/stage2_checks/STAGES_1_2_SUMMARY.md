# Stages 1 and 2: summary (2026-12-20, completed about 10:05)

## Constraints kept

- No training.
- No test-set evaluation.
- No test scores, maps or masks read.
- Trial results unchanged: 46 files verified against `session_2026-12-20/review_resumed/manifest_before.sha256`. Zero files changed under results/, checkpoints/ or cache/visa_256/.
- The GPU was unused (2 MiB, idle).

## Files

- **Stage 1:**
  - `protocol/protocol.json` (frozen), SHA-256 579ad79652dc3ad9fb5157d6fa0902aa814195e9b755cd5e8c082a3d649ce622 (also in `protocol/protocol.sha256`).
  - `protocol/EVALUATION_PROTOCOL.md`: a readable summary.
  - `src/provenance.py`: code and protocol hashes, now recorded by `src/experiment.py` (inference.json) and `src/evaluate.py` (metrics.json).
- **Stage 2:**
  - `src/synthetic.py`: generator v2 for synthetic defects on held-out normals.
  - `src/bootstrap.py`: stratified, paired image bootstrap, with validated histogram pixel metrics.
  - Tests: `tests/test_synthetic.py`, `tests/test_bootstrap.py`, `tests/test_provenance.py`.
  - Proxy sets for the two trial categories in `cache/proxy_256/` (held-out normals only).
  - Checks in `protocol/stage2_checks/`.

## Test results

- **56 passed:** the 39 earlier tests plus 17 new ones.
- **Proxy build** (`proxy_build_log.txt`):
  - pipe_fryum: 45 normals and 90 defects.
  - pcb3: 90 normals and 180 defects.
  - Areas 12–957 px, median 115 and 124.5 px. No family fallbacks.
- **Previews:** `proxy_preview_*.png`.
- **Real-scale bootstrap** (`bootstrap_scale_check_pcb3.txt`): controlled maps on the pcb3 proxy, 17.7 M pixels, B = 2000.
  - Binning error at most 2.9e-5 against exact metrics (tolerance 1e-4).
  - About 30 s per job; peak commit 1.9 GB.
  - Paired difference: clearly separated for sharp vs weak maps, exactly 0 for a map against itself.
