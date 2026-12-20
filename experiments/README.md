# experiments/

The place for new model fits and their results, kept apart from the frozen study.

**Everything in this folder except this README is ignored by Git** (see `.gitignore`), so new checkpoints
are not uploaded to GitHub or charged to the Git LFS quota by accident. To share a run, copy what is needed
elsewhere on purpose.

## Before running new fits

Neither existing entry point should be used for new fits as it is:

- `run_validation.py` (stage-3 proxy validation) always writes to the frozen `results_validation/` and
  `checkpoints/validation/`, and takes its jobs from the frozen `protocol/protocol.json`.
- `run.py` accepts `--results-dir` and `--checkpoint-dir`, but it also scores the **official VisA test split**.
  The protocol allowed one official test evaluation, and it has been done.

New fits therefore need a small separate script, or an output-folder option added to the validation
pipeline, that trains on the training split, scores only the held-out normals and the synthetic-defect
proxy, and writes under `experiments/<run-name>/`.

## Rules

- **Never write into the frozen folders:** `checkpoints/validation/`, `checkpoints/final/`,
  `results_validation/`, `results_final/`, `results_final_analysis/` and `protocol/`.
- **Don't evaluate new models on the official test split.** Any new test-set result is outside the frozen
  protocol and must be reported as a separate, post-hoc study.
- **Run one fitting job at a time** with `OPENBLAS_NUM_THREADS=1`. On a laptop, the binding limit is usually
  Windows' system commit memory, not the GPU's memory.

## Space

Approximate size of one run over the 12 categories: PatchCore ResNet18 checkpoints 1.2 GB, PaDiM about 2 GB,
PatchCore WRN50 4–5 GB, CAE about 0.3 GB. The image cache rebuilt for fitting (0.6–2.2 GB, in `cache/`) can be
deleted after the run.
