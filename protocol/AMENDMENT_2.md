# Amendment 2 (APPLIED): reduced stage-3 candidate grid, per-step memory gate, proxy caveats

**Status:** applied on 2026-12-20, before any stage-3 model was fitted. No proxy result and no test result of any candidate existed.

**Authority:** the user delegated the stage-3 efficiency decisions in writing: "Reassess the 144 fits and 240 evaluations. Remove redundant candidate configurations while retaining a scientifically meaningful comparison of CAE, PaDiM and PatchCore… If reducing candidates requires a protocol amendment, document and version it properly."

| | File | SHA-256 |
|---|---|---|
| Original frozen protocol, kept unchanged | `protocol/protocol_v1_frozen_2026-12-20.json` | 579ad79652dc3ad9fb5157d6fa0902aa814195e9b755cd5e8c082a3d649ce622 |
| After amendment 1, kept unchanged | `protocol/protocol_v2_amendment1_2026-12-20.json` | cbdd99f6d3b925e012f24aa41dc0b22e7a345487fbb080f91cc1b1ebf3bf7276 |
| After amendment 2, now binding | `protocol/protocol.json` | in `protocol/protocol.sha256` |

**Affects:** stage 3 only. The following are unchanged:
- the selection rule;
- the metrics and thresholds;
- the bootstrap;
- the seeds;
- the baselines;
- the synthetic-defect generator (still v3) and the proxy sets;
- the final-test rules.

## 1. Candidate grid: 12 fits and 20 candidates per category become 6 fits and 9 candidates

| Family | Kept (fits) | Candidates | Dropped |
|---|---|---|---|
| CAE | baseline | baseline | (none; the optional latent64 was already excluded) |
| PaDiM | baseline (R18, 100 dims), wrn50_dims100 | 2 | dims200 |
| PatchCore R18 (primary) | p3_r0.1 (baseline), p5_r0.1 | 4: each with `nn` and `reweighted` image scoring | p3_r0.01, p5_r0.01 |
| PatchCore WRN50 (secondary) | p3_r0.1 (baseline; the paper's standard setting) | 2: `nn` and `reweighted` | p3_r0.01, p5_r0.1, p5_r0.01 |

**Totals:**
- 72 fits instead of 144;
- 108 candidate evaluations instead of 240;
- estimated 4.4 h instead of 6.6 h, and 11.6 GB of checkpoints instead of 25.6 GB.

The estimates are from trial timings (`src/preflight.py`).

**Why these are the right ones to drop.** All the choices below were made before any result.
- **Every family keeps its baseline,** so the CAE, PaDiM and PatchCore comparison at the baseline settings is intact.
- **Coreset 0.01 is a speed and memory option.** The PatchCore paper reports equal or slightly lower accuracy than 0.1. Under the selection rule an option replaces the baseline only if it is significantly better on the proxy, so an efficiency option cannot be picked on accuracy. The R18 banks at 0.1 are already small, about 0.1 GB per category.
- **PaDiM dims200** is expected to change S little: the PaDiM paper's ablation shows that random reduction to 100 dimensions costs little accuracy. It also had two costs:
  - 7.4 GB of the 25.6 GB of checkpoints;
  - the block-wise covariance fit, whose GPU memory the stage-3 review found above the protocol's ~1 GB target (methods-2).
- **PatchCore WRN50 is the secondary family,** by the user's earlier instruction (R18 is the primary comparison with PaDiM). It keeps the paper's standard setting with both image scorings.
- **What remains is a small set of alternatives that could change a conclusion:**
  - a backbone alternative for PaDiM (WRN50);
  - a locality alternative for the primary PatchCore (neighbourhood 5);
  - the paper's image-score reweighting for both PatchCores. This costs no extra fit, since both scorings come from one bank.
- **Fewer candidates per family** also lower the chance that noise replaces a baseline.

## 2. Memory rules added for stage 3

The trigger was the user's instruction "Do not start a job if system commit is below the safe threshold". The review also found that the 5000 MB start gate was checked only once (F2 and F6), and free commit fell to 598 MB during the review when other applications grew.

- **Before each step:** each GPU step and each metric step starts only if free system commit is at least that step's estimated peak plus 1000 MB.
  - GPU steps use the peak commit estimates in `results_validation/preflight.json`.
  - Metric steps use 7.5 MB per proxy image (about 1 GB measured at 135 images, about 1.9 GB at 270).
- **If commit is short:** the driver waits up to 20 min, checking every 30 s. If commit is still short, it stops the run without starting the step and records the step as not started. This is not recorded as a memory failure, so it does not block a later run with the same settings.
- **After any memory failure:** the run stops, so that the cause is recorded before another job starts.
- **Unchanged:** the protocol's start gate (at least about 5000 MB free before stage 3 starts) and the rule against retrying identical settings.

## 3. Proxy caveat: known limitations of generator v3 (generator unchanged)

From review findings isolation_proxy-1 and isolation_proxy-2, both checked on held-out training normals only:

- **Capsules.** The background has an illumination gradient: mean rim brightness is 108–172 across the four sides. Measured against a single median background colour, this inflates the border-based threshold to 110–220.
  - The foreground covers only part of each capsule, mostly the darker cores. In the 48 images that do not fall back, it covers on average about a third of the capsule area (0.33 and 0.36 by two independent capsule masks).
  - 106 of 828 larger capsule blobs contain no foreground pixel at all.
  - 6 of 54 held-out images fall back to whole-image placement.
  - As a result, between 9 and 18 of the 108 capsules defects lie mostly off the capsules, depending on the capsule mask used.
- **Shadows and holes.** The colour-distance foreground includes cast shadows (fryum, macaroni2, pcb3) and, for fryum, the background seen through the holes. About a fifth of the defects in those three categories lie mostly on shadow or background pixels.

**Why the generator was not changed:**
- **First rule tried.** A median-absolute-deviation background threshold with shadow exclusion and small-hole filling made capsules worse: all 54 held-out images fell back to whole-image placement.
- **Second rule (the verifier's).** It fits the background as a least-squares colour plane to the image rim.
  - On capsules it removed the fallbacks and raised the coverage to 0.87.
  - It also enlarged the candle and macaroni2 foregrounds by about 15%.
  - Adopting it would mean generator v4, rebuilding all 12 proxy sets and repeating every proxy check.
- **Decision.** The user asked to fix only critical issues affecting correctness, data isolation, reproducibility or training stability. This limitation is none of those, so it is recorded here instead. The plane-fit rule is noted as the first improvement for any future generator version.

**Correction to the amendment-1 record:** AMENDMENT_1.md says that for capsules, generator v2 put every defect on one object (1–4% of the image). A reconstruction of v2 shows that it fell back to whole-image placement in 32 of 54 capsules held-out images, so v3 was an improvement over a worse baseline than stated there. AMENDMENT_1.md itself is left unchanged as the historical record.

**Effect:**
- Every candidate of a category is scored on the same proxy images, so these limitations affect all candidates alike (paired comparison).
- They do make the capsules, fryum, macaroni2 and pcb3 proxy terms less representative of real defects.
- The proxy remains a selection aid only; stage-4 test results are the evidence.

## Content diff against the amendment-1 version

- the new `amendments[1]` entry;
- `proxy_validation.caveat` extended by the text of section 3;
- `candidates.note` mentions the reduction;
- `candidates.padim` loses dims200;
- `candidates.patchcore_r18.grid.coreset_ratio` is [0.1];
- `candidates.patchcore_wrn50.grid` is neighbourhood [3], coreset_ratio [0.1];
- `candidates.dropped_by_amendment_2` is new;
- `memory_rules` gains the two stage-3 rules of section 2.
