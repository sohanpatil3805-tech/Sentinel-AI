# Stage 4 run record: OFFICIAL TEST evaluation of PatchCore ResNet18 `p3_r0.1_nn` (one-time, Option A)

**Status:** stage 4 has been executed once and frozen. **Stage 5 has NOT been started and is not approved.** Stage 5 covers the bootstrap confidence intervals, the formal 12- versus 10-category robustness judgement, the full-resolution AUPRO, the proxy-versus-test rank agreement and the final report.

**Every number below:**
- is an exact **point estimate** on the official VisA 1-class test set;
- has no confidence interval yet;
- falls under scope D-01: a single-method evaluation, with no comparison claims.

## 1. What was executed

| Item | Record |
|---|---|
| Approval | "Approve stage 4 execution with Option A" (2026-12-20). Earlier approvals: D-01, and the amendment-4 config change. File: `results_final/STAGE4_APPROVAL.json` |
| Protocol / code | protocol `ca80b34f799dc635b7b319362ffa3cd82dab1da6102f53d4db3003dadc0415b0` (amendment 4); code `73e954f58d5d859617170f9e6327250278bc962fbc66168d34a9524caec9d85b`. Both are recorded in every `metrics.json` |
| Models | the 12 frozen stage-3 checkpoints, copied to `checkpoints/final/patchcore_r18/` with hashes equal to `protocol/stage4_frozen_checkpoints.sha256`. `run.py` logged "loaded fitted model" in 12/12 jobs; **no fit took place** |
| Pre-registration | `results_final/pre_registration.json`, written before any test image was decoded |
| Start conditions | free commit 6,911–6,967 MB after Word and Chrome were closed; GPU idle; no other Python process |
| Command | `OPENBLAS_NUM_THREADS=1 D:\venvs\visa-patchcore\Scripts\python.exe -u run.py --methods patchcore_r18 --results-dir results_final --checkpoint-dir checkpoints/final` |
| Outcome | exit 0; all 12 categories ok; 230 s in total, including rebuilding the test-bearing cache `cache/visa_256/` |
| Resources | GPU peak 457 MiB; process peak commit 2,294–2,416 MB; lowest free system commit 4,393 MB; median test latency 12.7–27.3 ms per image (batch 1, model-side) |
| Test set | 2,162 images: 962 normal and 1,200 anomalous; 150–201 per category (100 anomalous each) |
| Thresholds | 99th percentile of the held-out normal image scores and per-image map maxima (protocol rule; held-out normals only) |
| Equivalence check | **did not meet its 1e-4 tolerance: deviation DEV-02** (`reports/DEVIATION_LOG.md`, `results_final/equivalence_check.json`). The cause is numerical, from held-out scoring at batch 8 against batch 1 in stage 3; inputs and models are identical. The impact is negligible: image thresholds move by at most 2.6e-4, and the held-out ranking is preserved (Spearman ≥ 0.99995). There was no refit and no rerun |
| Freeze | `results_final/manifest.sha256` (93 files, SHA-256 `c0b0d87d7eeb7192c060598b8f287f076ed8fb00f5383ed3910d685d36fb59bc`); `results_final/cache_visa_256.sha256` (36 files, `ae19a345dcf81087ac4b755377a547c152e85df5bd2f1b27fca4d2e52cbf9cf1`); every file in `results_final/` and `cache/visa_256/` is set read-only |

## 2. Point results (OFFICIAL TEST, stage 4)

| Category | Image AUROC | Image AP | Pixel AUROC | Pixel AP | AUPRO@0.3 | Image F1* | Pixel F1* |
|---|---|---|---|---|---|---|---|
| candle | 0.9637 | 0.9673 | 0.9894 | 0.2117 | 0.9486 | 0.7904 | 0.2762 |
| capsules | 0.7212 | 0.8542 | 0.9744 | 0.5656 | 0.7004 | 0.5972 | 0.5777 |
| cashew | 0.9530 | 0.9767 | 0.9895 | 0.5847 | 0.9301 | 0.7654 | 0.5945 |
| chewinggum | 0.9926 | 0.9967 | 0.9877 | 0.5967 | 0.8443 | 0.9637 | 0.2692 |
| fryum | 0.9216 | 0.9643 | 0.9643 | 0.4645 | 0.8498 | 0.7578 | 0.4573 |
| macaroni1 | 0.9345 | 0.9330 | 0.9899 | 0.0882 | 0.9421 | 0.2906 | 0.1493 |
| macaroni2 | 0.7416 | 0.7402 | 0.9718 | 0.0335 | 0.8686 | 0.3252 | 0.0890 |
| pcb1 | 0.9374 | 0.9265 | 0.9965 | 0.8543 | 0.9162 | 0.5532 | 0.7947 |
| pcb2 | 0.9264 | 0.9180 | 0.9856 | 0.1056 | 0.8857 | 0.7857 | 0.1699 |
| pcb3 † | 0.9406 | 0.9420 | 0.9882 | 0.1906 | 0.8662 | 0.7882 | 0.1985 |
| pcb4 | 0.9900 | 0.9896 | 0.9850 | 0.4147 | 0.8820 | 0.9436 | 0.4304 |
| pipe_fryum † | 0.9946 | 0.9975 | 0.9918 | 0.5858 | 0.9421 | 0.9798 | 0.5232 |
| **Mean, all 12 categories** | **0.9181** | 0.9338 | 0.9845 | 0.3913 | **0.8813** | 0.7117 | 0.3775 |
| **Mean, 10 untouched categories** | **0.9082** | 0.9267 | 0.9834 | 0.3919 | **0.8768** | 0.6773 | 0.3808 |

**Notes:**
- **Primary metrics** (protocol): image AUROC for detection and AUPRO@0.3 for localisation. The means are unweighted over categories.
- **\* F1** is measured at the held-out 99th-percentile thresholds. These are estimated from 45–90 normals per category and are therefore unstable (review F-09). F1 is a secondary metric.
- **† Test-exposed categories:** the official test sets of pcb3 and pipe_fryum were evaluated in the pre-protocol trial. The 10-category row excludes them.
- **Scope of the isolation claim:** the project's history is not fully test-isolated (see §3).
- **AUPRO** is computed at 256×256 with 8-connected regions. Differences below about 0.01 are not interpreted, and stage 5 adds the full-resolution reference AUPRO column.

## 3. Disclosures that apply to these numbers

1. **Single method (D-01).** No claim is made that PatchCore is better or worse than any other method. Published VisA results will appear in stage 5 only as context, with the setup differences stated: for example, published PatchCore image AUROC on VisA ranges from 90.3 to 94.3, but always with a WRN backbone (`IMPROVEMENT_RESEARCH.md` §2).
2. **Historical exposure.** The pcb3 and pipe_fryum test sets were seen in the trial. Both summary rows are reported, and conclusions follow the protocol's robustness rule in stage 5.
3. **DEV-01.** A test run before stage 4 read the test-split metadata and decoded 5 pipe_fryum test masks. No model touched test data.
4. **DEV-02.** The equivalence check exceeded its tolerance, for numerical reasons, with negligible impact (§1).
5. **Single seed and no intervals yet.** These are exact point estimates. Uncertainty from test-set sampling comes in stage 5; training-seed uncertainty is not covered (review F-07).
6. **Latency** is model-side only, at batch 1, on one RTX 3050 laptop GPU.
7. **Frozen results.** No setting, threshold or method choice may change now that these results have been seen. Any further analysis is labelled exploratory.

## 4. Not yet done (stage 5, needs approval)

- **Bootstrap analysis:** B = 2000 stratified resamples of whole images, `SeedSequence([0, category index])`, run from the frozen maps and scores. The driver script still has to be written and tested.
- **Reporting:** per-category 95% intervals; 12- and 10-category means with intervals; the robustness rule.
- **Additional analyses:**
  - threshold-sensitivity note;
  - full-resolution reference AUPRO;
  - proxy-versus-test rank agreement (diagnostic only);
  - published context table;
  - the final report.
