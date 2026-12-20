# Final stage-4 decision brief (PREPARATION ONLY; stage 4 and E1 NOT approved)

> **Status update, 2026-12-20 14:32.** The user approved Option A, the config change and amendment 4, and deferred E1.
>
> **Done (§7 steps 2–5):**
> - the config keys were added (code `73e954f5…`);
> - 73 tests passed;
> - code snapshots were taken;
> - amendment 4 was applied (protocol `ca80b34f…`; the amendment-3 version is archived as `protocol_v4_amendment3_2026-12-20.json`; the checkpoint manifest is `protocol/stage4_frozen_checkpoints.sha256`).
>
> **Disclosed deviation DEV-01:** the test run read test-split metadata and 5 test masks (`reports/DEVIATION_LOG.md`).
>
> **Remaining:** approval to **execute** stage 4 (steps 1 and 6–11), and the stage-5 script (blocker 6).
>
> The text below is kept as written before the approval.

- **Date:** 2026-12-20, about 14:30 IST.
- **Basis:** decision D-01 (scope: PatchCore ResNet18 only, no method-comparison claims) and the user's stated preference for Option A.
- **Inputs reviewed:** `DECISION_STAGE4_SCOPE.md`, `NEXT_EXPERIMENT_PROPOSAL.md`, `STAGE4_EVALUATION_PLAN.md`; the protocol (amendment 3, SHA-256 `0de167d3…ddba45`, unchanged); `run.py`, `src/experiment.py`, `src/evaluate.py`, `src/config.py`, `src/bootstrap.py` and `src/methods/patchcore.py`, by static reading only.
- **What was not done:** no training, fitting, inference, checkpoint loading or test-data access, and no change to system settings.

**Labels used below:**
- **[Verified]** was checked against files or the system.
- **[Estimate]** is not measured.
- **[Recommendation]** is the author's proposal.

## 1. Recommendations in one paragraph

**Choose Option A**: score the official test set once with the 12 existing, hash-verified stage-3 checkpoints. **Defer E1**, and do not run it before stage 4. Option A has two costs:
- a small, behaviour-preserving code change, without which the existing driver refuses the stage-3 checkpoints (§2);
- a clarifying protocol amendment 4, because the protocol currently reads "fresh runs with the frozen code".

Free commit is **just** above the 5 GB start gate (5,065 MB now, 4,830 MB earlier), and the stage-4 driver has no commit gate of its own. Close heavy applications and check commit by hand before starting. Stage 4 is executable once the six blockers in §6 are cleared.

## 2. Code facts that shape both options [Verified, static reading]

| Fact | Evidence | Consequence |
|---|---|---|
| The trial driver `run.py` is the existing test-evaluation path: it decodes the test set (`load_category`), fits or loads, scores the held-out normals (batch 8) and the test set (batch 1, timed), saves float32 maps and predictions, and computes the thresholds and point metrics (`evaluate.py`) | `src/experiment.py` lines 86–176; `src/evaluate.py` | stage 4 can reuse tested code instead of new code |
| `run.py` loads a checkpoint only if `payload["config"] == cfg`, and otherwise exits | `src/experiment.py` lines 119–124 | — |
| The stage-3 checkpoint config is `METHODS["patchcore_r18"]` **plus** `neighbourhood: 3` and `image_scoring: "nn"` (`src/validation.py: job_config`) | `validation_inference.json` records | — |
| `METHODS["patchcore_r18"]` lacks those two keys, and `--set` overrides only existing keys (`config.method_config`) | `src/config.py` lines 48–52, 85–103 | **Option A cannot run on the current code.** `run.py` would refuse the stage-3 checkpoints |
| The PatchCore defaults are `neighbourhood` 3 and `image_scoring` "nn" | `src/methods/patchcore.py` lines 125–126 | adding the two keys with these values to `METHODS` changes no computation; it only makes the configs equal |
| The checkpoint payload keys are the same in stage 3 and in `run.py` (`config`, `state`, `fit_record`) | both writers and the loader | stage-3 checkpoints are loadable once the configs match |
| `run.py` has no commit gate: no 5,000 MB start check and no per-step gate | `grep` of `run.py` | the protocol's start rule must be checked by hand, or added as code |
| The B = 2000 bootstrap (`src/bootstrap.bootstrap_job`) is implemented and its components are unit-tested (`tests/test_bootstrap.py`: stratified resampling, weighted image metrics, histogram pixel metrics, coverage, paired differences). `bootstrap_job` itself has no direct test, and no driver calls it | `grep` | confidence intervals need a stage-5 analysis script (new code), using the saved maps and scores |
| `run.py --force` deletes the job's checkpoint | `src/experiment.py` line 99 | never pass `--force` in stage 4 |

## 3. Option A versus Option B

| Criterion | Option A: score with the existing stage-3 checkpoints | Option B: refit 12 models with the frozen recipe, then score |
|---|---|---|
| Model provenance | exactly the 12 models validated in stage 3; SHA-256 listed in `audit_stage3/provenance_audit.md`; the stage-3 proxy evidence applies directly | new models from the same recipe and seed. GPU nondeterminism (float16 projections in the coreset, argmax ties) may make them differ slightly from the validated ones, by an unmeasured amount |
| Training data | the same 90% fit split (seed 0), fitted from `cache/train_only/` in stage 3 | the same split, fitted from the rebuilt `cache/visa_256/`. The two loaders' training rows were verified pixel-identical for pcb3 and pipe_fryum only; for the other 10 categories this is expected (same decoder) but unverified |
| Code | needs one behaviour-preserving change: add `neighbourhood` 3 and `image_scoring` "nn" to `METHODS["patchcore_r18"]`. The code hash changes from `e9f4302c…`; the model weights do not | runs on the current code, identical to fingerprint `e9f4302c…`, with no change. The recorded config lacks the two keys, but behaves identically through the defaults |
| Protocol wording ("fresh runs with the frozen code") | needs clarification by amendment 4: "fresh scoring into `results_final/` with the frozen models; the code changed only to make configs comparable" | literal |
| Reproducibility | the test results are tied to hashed, archived models, and anyone can rescore them | tied to newly fitted models. Bonus: the refitted banks can be compared bitwise with the stage-3 banks, which measures fit reproducibility directly |
| Evaluation validity | strongest chain: validated model → one test pass | valid, but rests on the assumption that a refit equals the validated model |
| Equivalence check | held-out normals rescored in stage 4 (batch 8) versus the saved stage-3 proxy normal scores (batch 1), same models; expected to agree within about 1e-4 | the same check measures refit differences, so a large difference would be ambiguous |
| Extra compute | none for fitting | about 22 min of fitting ([Verified] stage-3 fit total 1,311 s) |
| Extra disk | about 1.2 GB of checkpoint copies (or none, if loaded in place by new code) | about 1.2 GB of new checkpoints |
| Peak process commit | ≤ 2.8 GB per GPU step ([Verified] stage 3) | the same; the fit step peaked at 2.78 GB in stage 3 |
| Academic limitation | one code edit after stage 3, behaviour-preserving, which must be shown by tests and the equivalence check | the tested models are not byte-identical to the validated ones, which must be disclosed |

**[Recommendation] Option A,** with these safeguards:
1. the two-key `METHODS` change, reviewed and fingerprinted;
2. checkpoints **copied** (not moved) into `checkpoints/final/patchcore_r18/<category>.pt`, with SHA-256 verified before and after copying;
3. amendment 4 recording the clarification;
4. the equivalence check of §7 step 9 as an abort or deviation criterion.

**Why A over B:** it gives the cleanest evidential chain (the validated models are the tested models), at the cost of a disclosed configuration-key edit that changes no computation.

**When to choose B instead:** if the user prefers no code change at all. B's cost is about 22 more minutes and a disclosed "refit equals validated?" uncertainty.

## 4. E1 before stage 4, or deferred?

| Choice | Consequences for test integrity | Research contribution | Cost |
|---|---|---|---|
| E1 runs **before** stage 4 (pre-registered, amendment 4) | clean: any promoted arm (still PatchCore R18, so D-01 holds) is fixed before the test set is seen | highest: a pre-registered ablation (aggregation, resolution) plus a clean test of the winner | about 3–3.5 h of run time, code changes, two new caches; delays stage 4 |
| E1 runs **after** stage 4 | E1's proxy results stay valid, but **no E1 arm can ever be cleanly test-evaluated on VisA**, because the test set will have been seen. Any test numbers for E1 arms would be post-hoc and exploratory (protocol `reporting.post_hoc`) | proxy-only ablation; weaker | the same cost |
| E1 **permanently deferred** | stage 4 evaluates the frozen baseline once, with nothing else to contaminate | the project contributes an evaluation of a fixed configuration plus an error analysis | none |

**[Recommendation] Defer E1, and do not run it before stage 4.** Reasons:

1. **The user's direction:** evaluate the existing 12 models; E1 is not needed for that.
2. **Weak selection evidence:** E1's arms would be selected on a proxy with documented validity problems (capsules foreground, shadow and hole placement), and with residual circularity, since the weak categories were identified on the same normals.
3. **Size of the change:** E1 needs new code, a 384-px generator setting and about 3.5 h. That is the opposite of the "small and efficient" completion goal.
4. **Low risk of losing value:** the frozen baseline gives a clean, single, pre-registered test evaluation.

**What the user accepts by deferring:** if E1 is ever wanted with a clean test evaluation, the only time is **now, before stage 4**. After stage 4, E1 can only be reported as proxy-only exploratory work, labelled as such and never used to claim test performance.

**Middle path, if a research contribution is wanted [Recommendation, optional]:** run only the zero-fit aggregation arms A1 and A2 before stage 4.
- **Cost:** about 20–30 min of rescoring the frozen checkpoints on a fresh proxy, plus small code and amendment 4.
- **Use:** report them as a proxy ablation. Stage 4 still evaluates only the frozen `nn` baseline, unless the pre-registered rule promotes an arm.

This is not recommended by default, because it still requires checkpoint loading, new code and an amendment before stage 4.

## 5. Resource readiness (read-only, 2026-12-20 ~14:25) [Verified unless marked]

| Resource | Now | Stage-4 need | Status |
|---|---|---|---|
| Free system commit | **5,065 MB** (limit 17,101, used 12,036). It was 4,830 MB at the review, and the stage-3 run low was 1,461 MB | protocol start gate ≥ 5,000 MB; peak per GPU step ≤ 2.8 GB (stage-3 measurement); metric step ≤ 1.4 GB | **marginal pass**; it fluctuates around the gate |
| Why the limit is 17,101 MB | 16,077 MB RAM + a 1,024 MB page file at its *initial* size (setting 1,024–4,096 MB, current usage 93 MB) | — | Windows can grow the page file up to 4,096 MB on demand, so the limit can reach about 20,173 MB. That headroom exists but is **not** counted by the gate, which reads current free commit. Earlier limits of 17,422 and 18,718 MB show it growing and shrinking. No setting was changed |
| Commit consumers | VS Code 2,582 MB private (16 processes), Chrome 877 MB, svchost 530 MB (92 processes), Defender 444 MB, Explorer 362 MB, Word 308 MB, Claude 296 MB, WebView2 223 MB, Antigravity 153 MB | — | closing Word and Chrome would free about 1.2 GB [Estimate], giving about 6.2 GB free |
| Physical RAM | 6,419 MB available of 16,077 MB | ≤ 2 GB per step | OK |
| GPU | RTX 3050 6 GB, 0 MiB used, no compute apps | ≤ 380 MB reserved (stage 3) | OK |
| Disk (D:) | 71 GB free | about 4 GB: cache 2.2 GB, maps 0.57 GB, checkpoint copies 1.2 GB | OK |
| Python processes | none running | one at a time | OK |
| Gate enforcement | `run.py` has none | protocol start rule | **manual check required** (§7 step 6), or an approved code gate |

**Readiness verdict:** **conditionally ready.** It is ready if Word and Chrome are closed shortly before the run, the manual check shows ≥ 5,000 MB (6,000 MB is advisable for margin), and the system monitor runs throughout.

## 6. Remaining blockers (each needs the user's explicit approval or action)

1. **Stage-4 execution approval:** not given.
2. **Option A code change:** adding the two `METHODS` keys. Without it, Option A cannot run.
3. **Amendment 4 (clarification only):**
   - what it states: "fresh runs" = fresh scoring of the frozen stage-3 models into `results_final/`; the configuration-key edit; the manual commit check; and E1 deferred;
   - the change of record: a new protocol hash, with the amendment-3 version archived like the earlier ones;
   - what it keeps: D-01 stays in force.
4. **Test suite:** must pass on the code to be used. It was never recorded after the 11:19 edits (review F-05).
5. **Code snapshot:** there is no version control (review F-03). At minimum, a hashed zip of `src/`, `run*.py` and `tests/` must be taken before the run.
6. **Stage-5 analysis script:** needed for the bootstrap intervals and the 12- and 10-category summaries. It is new code and can be written after stage 4, from the saved maps and scores, without touching the models again.

## 7. Exact actions after approval (Option A)

None of these has been performed.

1. **Approval record:** write `results_final/STAGE4_APPROVAL.json` (date, approver quote, protocol hash, Option A, configuration list `[patchcore_r18 p3_r0.1_nn]`).
2. **Code change:** add `"neighbourhood": 3, "image_scoring": "nn"` to `src/config.py` `METHODS["patchcore_r18"]`. Record the new code fingerprint.
3. **Tests:** `OPENBLAS_NUM_THREADS=1 D:\venvs\visa-patchcore\Scripts\python.exe -m pytest -q`; archive the output with the code hash. Abort if anything fails.
4. **Snapshot:** zip `src/`, `run.py`, `run_validation.py`, `tests/` and `protocol/`, and record its SHA-256.
5. **Amendment 4:** apply it, archive `protocol_v4_amendment3_2026-12-20.json` with its `.sha256`, and update `protocol.sha256` and `EVALUATION_PROTOCOL.md`.
6. **Pre-flight (manual):**
   - no other Python process;
   - GPU idle;
   - free commit ≥ 5,000 MB (advisable 6,000 MB);
   - disk ≥ 5 GB;
   - SHA-256 of the 12 stage-3 checkpoints equal to `provenance_audit.md`;
   - `split_csv/1cls.csv` = `a48557e6…`.
7. **Copy the checkpoints:** copy (not move) `checkpoints/validation/patchcore_r18/p3_r0.1/<category>.pt` to `checkpoints/final/patchcore_r18/<category>.pt`, verify the hashes, and write `results_final/pre_registration.json` (§2.2 of the plan).
8. **Run stage 4:** `OPENBLAS_NUM_THREADS=1 D:\venvs\visa-patchcore\Scripts\python.exe -u run.py --methods patchcore_r18 --results-dir results_final --checkpoint-dir checkpoints/final`. **Never pass `--force`.**
   - **What it does:** builds `cache/visa_256/` (test-bearing), loads each checkpoint (it exits on any config mismatch), scores the held-out normals and then the test set, saves float32 maps and predictions, and computes the point metrics and thresholds.
   - **Monitoring:** run it with the system monitor on (`run.py` starts `src/sysmon` by default). Print no test metrics until all 12 categories have finished.
9. **Equivalence check (before reading any test metric):** for each category, compare `val_scores_default` in `predictions.npz` with the label-0 entries of the stage-3 `proxy_scores.npz`; these are the same held-out images and the same model. If max |Δ| > 1e-4, record a deviation and investigate before reporting.
10. **Freeze:** hash `results_final/` into `results_final/manifest.sha256`, and mark `cache/visa_256/` and `results_final/` read-only.
11. **Stage 5** (approval may be bundled): write and test the bootstrap analysis script (B = 2000, `SeedSequence([0, category index])`). Report:
    - per-category metrics with 95% intervals;
    - 12-category and 10-untouched-category means;
    - the robustness rule;
    - the threshold-sensitivity note;
    - the full-resolution AUPRO column;
    - the proxy-versus-test rank agreement (diagnostic);
    - published context per D-01;
    - the historical-exposure disclosure.

**Estimated duration [Estimate]:** steps 2–7 about 30 min, mostly the tests; step 8 about 30–60 min, dominated by decoding about 10,800 JPEGs for the cache (unmeasured), with GPU scoring about 1–2 min; stage-5 scripting and analysis 1–2 h.

## 8. Final stage-4 authorization checklist

| # | Item | Required state before step 8 |
|---|---|---|
| **Scope and approval** | | |
| 1 | Scope D-01 (PatchCore R18 only, no comparison claims) | approved ✔ (2026-12-20) |
| 2 | Stage-4 execution approved in writing | ☐ |
| 3 | Option A or B chosen | ☐ (A recommended) |
| 4 | E1 decision recorded (deferred, recommended) | ☐ |
| **Protocol and code** | | |
| 5 | Amendment 4 applied, with earlier versions archived and hashes verified | ☐ |
| 6 | Code change (Option A) reviewed; new fingerprint recorded | ☐ |
| 7 | Test suite passes; output archived | ☐ |
| 8 | Code snapshot hashed | ☐ |
| **Data isolation** | | |
| 9 | Only `run.py --results-dir results_final` decodes test images; no other script reads `cache/visa_256/` | ☐ |
| 10 | Fit and held-out split = stage-3 split (seed 0, verified per category by the loader's disjointness rules) | ☐ |
| 11 | Thresholds from held-out normals only (protocol rule) | ☐ |
| 12 | No test metric printed or opened before all 12 categories finish | ☐ |
| **Checkpoint identity** | | |
| 13 | 12 checkpoint SHA-256 equal to `provenance_audit.md`, before and after copying | ☐ |
| 14 | Loaded config = stage-3 config (enforced by `run.py`) | ☐ |
| 15 | Equivalence check (§7 step 9) passes, or a deviation is recorded | ☐ |
| **One-time evaluation** | | |
| 16 | One pass; reruns only after a recorded memory failure, as a documented deviation; never `--force` | ☐ |
| 17 | `results_final/` hashed and read-only after completion | ☐ |
| **Metrics and reporting** | | |
| 18 | Protocol metrics: image AUROC (primary), AUPRO@0.3 (primary), image AP, pixel AUROC and AP, F1, precision and recall at held-out thresholds, latency, memory | ☐ |
| 19 | Per-category 95% bootstrap intervals; 12-category and 10-untouched-category means; robustness rule | ☐ (stage 5) |
| 20 | Tables labelled "OFFICIAL TEST (stage 4)"; never mixed with trial or proxy numbers | ☐ |
| 21 | Published numbers shown only as context, with the setup differences stated (D-01) | ☐ |
| **Historical test exposure** | | |
| 22 | pcb3 and pipe_fryum footnoted in every per-category table; trial results kept separate; "history not fully test-isolated" stated | ☐ |
| **Resources** | | |
| 23 | Free commit ≥ 5,000 MB at start (manual check), heavy applications closed, system monitor on, GPU idle, one process | ☐ |

## 9. Failure and abort conditions

| Condition | Action |
|---|---|
| A checkpoint hash mismatch, or `run.py` config-mismatch exit | **abort** before any test image is scored; investigate |
| Free commit < 5,000 MB at start | do not start; close applications; re-check |
| A memory failure during a category | stop. It is recorded (`error.json`) and never retried with identical settings. A changed setting is a documented deviation for that category |
| Equivalence check max \|Δ\| > 1e-4 | record a deviation and investigate before reporting. Do not refit (that would turn A into B after seeing test-side outputs) |
| Any accidental early view of test metrics | record it in the deviation log; it must not change any setting |
| A test-cache build failure | stop; nothing is scored for that category; fix and resume (cache building is not evaluation) |
| Any wish to change settings after seeing results | forbidden by the protocol; such analyses are labelled exploratory |

## 10. Documentation corrected in this preparation (facts only; D-01 and protocol hashes untouched)

`STAGE4_EVALUATION_PLAN.md` received the following corrections, each marked "corrected 2026-12-20":
1. Option A also needs a code change, not only a protocol clarification.
2. The existing `run.py` can act as the single stage-4 gatekeeper.
3. `run.py` saves maps as float32, not float16.
4. The bootstrap belongs to stage 5, and its driver does not exist yet.
5. Test sets have 150–201 images per category, derived from the VisA paper's counts minus the stage-3 training counts; no test label was read.
6. `run.py` has no commit gate.
7. The disk estimate rises to about 4 GB, because the rebuilt cache holds every image (about 2.2 GB).
