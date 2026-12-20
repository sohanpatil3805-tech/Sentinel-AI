# Amendment 4 (APPLIED): stage 4 scores the frozen stage-3 models (Option A); E1 deferred

- **Status:** applied on 2026-12-20, about 14:32 IST, before any stage-4 run. No official test image has been scored, and no stage-4 result exists.
- **Approval (verbatim):** "Approve Option A config change and amendment 4, defer E1".
- **Not approved by this amendment:** *executing* stage 4, which still needs a separate, explicit approval.

| Version | File | SHA-256 |
|---|---|---|
| Original frozen protocol, unchanged | `protocol/protocol_v1_frozen_2026-12-20.json` | `579ad79652dc3ad9fb5157d6fa0902aa814195e9b755cd5e8c082a3d649ce622` |
| After amendment 1, unchanged | `protocol/protocol_v2_amendment1_2026-12-20.json` | `cbdd99f6d3b925e012f24aa41dc0b22e7a345487fbb080f91cc1b1ebf3bf7276` |
| After amendment 2, unchanged | `protocol/protocol_v3_amendment2_2026-12-20.json` | `339f360a198ea1fd2f2e10729c9bc8485c6944afd713bebbf9036570aa36fb97` |
| After amendment 3, unchanged | `protocol/protocol_v4_amendment3_2026-12-20.json` | `0de167d3790c400a7040d3243e562520d5e8fbae58ea05d5a6e3619b82ddba45` |
| After amendment 4, **binding** | `protocol/protocol.json` | `ca80b34f799dc635b7b319362ffa3cd82dab1da6102f53d4db3003dadc0415b0` |
| Frozen stage-4 checkpoint manifest | `protocol/stage4_frozen_checkpoints.sha256` | `2bc4dc5b35a0211b8799c428096bfd790684966ef2561a971a082488ca882aa2` |

## What changed

1. **Option A: no refit.** Stage 4 scores the 12 frozen stage-3 checkpoints (`checkpoints/validation/patchcore_r18/p3_r0.1/<category>.pt`) on the official test set into `results_final/`.
   - "Fresh runs" in `final_test.categories` means fresh *scoring* of these frozen models.
   - The checkpoints are **copied**, not moved, to `checkpoints/final/patchcore_r18/<category>.pt`, with their SHA-256 verified against the manifest before and after the copy.
   - The 12 hashes equal those recorded by the stage-3 audit (verified at 14:32).
2. **Configuration keys made explicit.**
   - **Edit:** `src/config.py` `METHODS["patchcore_r18"]` gains `"neighbourhood": 3` and `"image_scoring": "nn"`. These are PatchCore's built-in defaults (`src/methods/patchcore.py`), so nothing is computed differently.
   - **Effect:** `run.py`'s config now equals the config stored in all 12 stage-3 records (verified). `run.py` loads a checkpoint only on exact config equality, so before this edit it refused them.
   - **Code fingerprint:** `e9f4302c…b503780` → `73e954f58d5d859617170f9e6327250278bc962fbc66168d34a9524caec9d85b`.
   - **Snapshots:** `code_snapshots/stage3_code_e9f4302c.zip` (SHA-256 `16e1d287…`) holds the stage-3 code, and `code_snapshots/stage4_code_amendment4.zip` (SHA-256 `cf76a473…`) holds the changed code.
   - **Tests:** 73 passed (`code_snapshots/test_runs/pytest_after_amendment4_config.txt`). They include a new test showing that the stage-4 config equals the stage-3 checkpoint config, and that the explicit keys behave exactly like the defaults.
3. **Stage-4 memory rule.** `run.py` has no commit gate. So, immediately before the start:
   - free system commit of at least 5000 MB is checked by hand (6000 MB is advisable);
   - heavy applications are closed;
   - the system monitor runs throughout.
4. **Equivalence check.** Before any test metric is read, each category's held-out normal scores from stage 4 are compared with the label-0 scores in its stage-3 `proxy_scores.npz`. These are the same images and the same model.
   - A maximum absolute difference above 1e-4 is recorded as a deviation and investigated.
   - It is never answered by refitting.
5. **E1 deferred.** `reports/NEXT_EXPERIMENT_PROPOSAL.md` does not run before stage 4. Any later E1 work is proxy-only and exploratory, and it never supports a test-performance claim.
6. **Reporting scope D-01 is binding** (`reports/DECISION_STAGE4_SCOPE.md`):
   - single-method evaluation, with no method-comparison claims;
   - published results only as context, with the setup differences stated.
7. **Test hygiene before stage 4.** Test runs before stage 4 exclude the dataset tests that read test-split metadata or masks: the `needs_visa` tests in `tests/test_data.py`. This follows deviation DEV-01 below.

**Unchanged:**
- metrics, thresholds (99th percentile of the held-out normals), the bootstrap, seeds and data splits;
- the configuration, categories and selection;
- the trial and stage-3 artifacts;
- decision D-01.

## Disclosed deviation DEV-01 (full record in `reports/DEVIATION_LOG.md`)

The 73-test run that verified the code change included `tests/test_data.py`, a dataset-integrity test from the trial era. It did the following:
- parsed the split CSV, including the test labels, and asserted the published counts;
- checked that every test image and mask file exists, without decoding any image;
- read the pcb3 annotation file;
- decoded 5 pipe_fryum test-anomaly masks.

What this did not involve:
- No model processed any test image, no score or metric was computed, and no setting depends on this access. The models were frozen in stage 3.
- pipe_fryum and pcb3 were already exposed in the pre-protocol trial.
