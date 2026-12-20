# Stage-3 provenance audit

Read-only verification of the existing stage-3 records. Checkpoints were hashed but never loaded, and no file outside `results_validation/audit_stage3/` was written.

## Fingerprints

| Item | Expected | Found | Match |
|---|---|---|---|
| protocol/protocol.json SHA-256 | 0de167d3790c400a7040d3243e562520d5e8fbae58ea05d5a6e3619b82ddba45 | 0de167d3790c400a7040d3243e562520d5e8fbae58ea05d5a6e3619b82ddba45 | True |
| protocol/protocol.sha256 entry | same | 0de167d3790c400a7040d3243e562520d5e8fbae58ea05d5a6e3619b82ddba45 | True |
| code fingerprint (run.py + src/**/*.py, 23 files) | e9f4302cee8de4fb93b92970dddd976e8cdafa0cef9b3ab60fe7d9230b503780 | e9f4302cee8de4fb93b92970dddd976e8cdafa0cef9b3ab60fe7d9230b503780 | True |
| preserved `protocol/protocol_v1_frozen_2026-12-20.json` | 579ad79652dc3ad9fb5157d6fa0902aa814195e9b755cd5e8c082a3d649ce622 (its .sha256) | 579ad79652dc3ad9fb5157d6fa0902aa814195e9b755cd5e8c082a3d649ce622 | True |
| preserved `protocol/protocol_v2_amendment1_2026-12-20.json` | cbdd99f6d3b925e012f24aa41dc0b22e7a345487fbb080f91cc1b1ebf3bf7276 (its .sha256) | cbdd99f6d3b925e012f24aa41dc0b22e7a345487fbb080f91cc1b1ebf3bf7276 | True |
| preserved `protocol/protocol_v3_amendment2_2026-12-20.json` | 339f360a198ea1fd2f2e10729c9bc8485c6944afd713bebbf9036570aa36fb97 (its .sha256) | 339f360a198ea1fd2f2e10729c9bc8485c6944afd713bebbf9036570aa36fb97 | True |

Every category's `validation_inference.json` (GPU step) and `proxy_metrics.json` (metric step) records the same code and protocol hashes, checked one by one in the table below.

## Approved configuration

```
{
 "kind": "patchcore",
 "backbone": "resnet18",
 "layers": [
  "layer2",
  "layer3"
 ],
 "neighbourhood": 3,
 "coreset_ratio": 0.1,
 "image_scoring": "nn",
 "proj_dim": 128,
 "n_start": 10,
 "batch_size": 8,
 "nn_chunk_mb": 64
}
```

One fit per category, 12 fits in total. The selection had one candidate, `p3_r0.1_nn`, and no alternative configuration was evaluated.

## Per-category files

| Category | run folder files | checkpoint (MB) | proxy images/masks/meta | config = approved | proxy hash = recorded | code hash (GPU / metric step) | protocol hash (GPU / metric step) | error / not_started | maps present |
|---|---|---|---|---|---|---|---|---|---|
| candle | all 5 present | 121.5 | present | True | True | e9f4302c / e9f4302c | 0de167d3 / 0de167d3 | none | 0 |
| capsules | all 5 present | 73.2 | present | True | True | e9f4302c / e9f4302c | 0de167d3 / 0de167d3 | none | 0 |
| cashew | all 5 present | 60.8 | present | True | True | e9f4302c / e9f4302c | 0de167d3 / 0de167d3 | none | 0 |
| chewinggum | all 5 present | 61.2 | present | True | True | e9f4302c / e9f4302c | 0de167d3 / 0de167d3 | none | 0 |
| fryum | all 5 present | 60.8 | present | True | True | e9f4302c / e9f4302c | 0de167d3 / 0de167d3 | none | 0 |
| macaroni1 | all 5 present | 121.5 | present | True | True | e9f4302c / e9f4302c | 0de167d3 / 0de167d3 | none | 0 |
| macaroni2 | all 5 present | 121.5 | present | True | True | e9f4302c / e9f4302c | 0de167d3 / 0de167d3 | none | 0 |
| pcb1 | all 5 present | 122.1 | present | True | True | e9f4302c / e9f4302c | 0de167d3 / 0de167d3 | none | 0 |
| pcb2 | all 5 present | 121.7 | present | True | True | e9f4302c / e9f4302c | 0de167d3 / 0de167d3 | none | 0 |
| pcb3 | all 5 present | 122.3 | present | True | True | e9f4302c / e9f4302c | 0de167d3 / 0de167d3 | none | 0 |
| pcb4 | all 5 present | 122.1 | present | True | True | e9f4302c / e9f4302c | 0de167d3 / 0de167d3 | none | 0 |
| pipe_fryum | all 5 present | 60.8 | present | True | True | e9f4302c / e9f4302c | 0de167d3 / 0de167d3 | none | 0 |

## Checkpoint SHA-256 (hashed, not loaded)

| Category | SHA-256 |
|---|---|
| candle | e9a79afc3f6e0a2977efeb49586393c189e17da56a6decef3c4f7ac81e4790ad |
| capsules | 0e2f02aa4d1a3728ac51a545b8586befc92ef471372b959872d8f17b13fc1bd7 |
| cashew | fb35942fb8c9650f8423b3adb699b816e5c34b462aa62f367f12a7aba3857fc0 |
| chewinggum | b5da837e488c5b852b893da9229a26a5537b30df0d49f39a2ac55dbd074a4135 |
| fryum | 8e1c50a2c67101b9ccbcdc70ea7be0c449cd868f4b7b7c718badcdea9cf164f3 |
| macaroni1 | 49a73faeaa56b45b0f73d7df6fa4fe72ea08bace73874d6399f69506545098c7 |
| macaroni2 | 0855c9a4501012eab0f1c02b9766539401985b149bf9ce74d9b72611cf1afa01 |
| pcb1 | 368d2c73cfe5d3fd724e8fd5ac55e22d9c99a1c9d55c94ac8a0a1fa77cb66ae9 |
| pcb2 | 486d7f07e6f1d211d7db2011cc42a766f49da1c83e63b6a92936b753b1d6cc7d |
| pcb3 | 0b0e735aa0810e327f4828d28d8bc416de4220667ef95d5d94320e85c8fea142 |
| pcb4 | bc82e6b00d89ef277853724e622d179c52f3d670c86943fee7f675f6779d8e95 |
| pipe_fryum | 221bcf8d71c962908b065f450b0d78875fdc03c76d4573a69cc990f403f5934c |

## Run timing and environment

- **First GPU step started:** 2026-12-20 12:35:44; last metric step evaluated 2026-12-20 13:05:00.
- **Environment (recorded per job):** {'python': '3.13.5', 'torch': '2.11.0+cu128', 'cuda': '12.8', 'cudnn': 91900, 'gpu': 'NVIDIA GeForce RTX 3050 6GB Laptop GPU', 'numpy': '2.5.5'}.
- **Generator version:** [3].
- **Result label in every record:** "PROXY VALIDATION (synthetic defects on held-out normals), not test results".
- **Other stage-3 job folders under results_validation:** none.

## Selection record

- **selection.json provenance:** {'code_sha256': 'e9f4302cee8de4fb93b92970dddd976e8cdafa0cef9b3ab60fe7d9230b503780', 'code_files': 23, 'protocol_sha256': '0de167d3790c400a7040d3243e562520d5e8fbae58ea05d5a6e3619b82ddba45'}.
- **Families not selected:** none.
- **Selected candidate:** `p3_r0.1_nn`, the only candidate of the only family, so the selection confirms the configuration rather than comparing alternatives.

## Numerical consistency checks (no model, no inference)

| Category | Check | Recorded | Recomputed | OK |
|---|---|---|---|---|
| candle | image AUROC recomputed from proxy_scores.npz (sklearn) | 0.9999382716 | 0.9999382716 | True |
| candle | image AP recomputed from proxy_scores.npz (sklearn) | 0.9999693063 | 0.9999693063 | True |
| candle | S = 0.5 image AUROC + 0.5 AUPRO | 0.9938663831 | 0.9938663831 | True |
| candle | median latency recomputed from latency_ms | 27.5271 | 27.5271 | True |
| candle | labels/kinds in scores equal proxy meta | 1 | 1 | True |
| candle | bootstrap category index | 0 | 0 | True |
| candle | bootstrap samples per metric | 2000 | 2000 | True |
| candle | first 200 bootstrap image AUROCs re-derived from scores and the protocol seed | 0 | 2.220446049e-16 | True |
| candle | pixel bootstrap medians near the exact pixel metrics (|diff| < 0.05; maps gone, so no exact re-derivation) | 0 | 0.001162888117 | True |
| capsules | image AUROC recomputed from proxy_scores.npz (sklearn) | 0.7016460905 | 0.7016460905 | True |
| capsules | image AP recomputed from proxy_scores.npz (sklearn) | 0.8447391871 | 0.8447391871 | True |
| capsules | S = 0.5 image AUROC + 0.5 AUPRO | 0.7528132346 | 0.7528132346 | True |
| capsules | median latency recomputed from latency_ms | 16.8475 | 16.8475 | True |
| capsules | labels/kinds in scores equal proxy meta | 1 | 1 | True |
| capsules | bootstrap category index | 1 | 1 | True |
| capsules | bootstrap samples per metric | 2000 | 2000 | True |
| capsules | first 200 bootstrap image AUROCs re-derived from scores and the protocol seed | 0 | 2.220446049e-16 | True |
| capsules | pixel bootstrap medians near the exact pixel metrics (|diff| < 0.05; maps gone, so no exact re-derivation) | 0 | 0.006172606534 | True |
| cashew | image AUROC recomputed from proxy_scores.npz (sklearn) | 0.9883950617 | 0.9883950617 | True |
| cashew | image AP recomputed from proxy_scores.npz (sklearn) | 0.9946724912 | 0.9946724912 | True |
| cashew | S = 0.5 image AUROC + 0.5 AUPRO | 0.9837365232 | 0.9837365232 | True |
| cashew | median latency recomputed from latency_ms | 14.3557 | 14.3557 | True |
| cashew | labels/kinds in scores equal proxy meta | 1 | 1 | True |
| cashew | bootstrap category index | 2 | 2 | True |
| cashew | bootstrap samples per metric | 2000 | 2000 | True |
| cashew | first 200 bootstrap image AUROCs re-derived from scores and the protocol seed | 0 | 2.220446049e-16 | True |
| cashew | pixel bootstrap medians near the exact pixel metrics (|diff| < 0.05; maps gone, so no exact re-derivation) | 0 | 0.004661566345 | True |
| chewinggum | image AUROC recomputed from proxy_scores.npz (sklearn) | 0.9997530864 | 0.9997530864 | True |
| chewinggum | image AP recomputed from proxy_scores.npz (sklearn) | 0.9998778999 | 0.9998778999 | True |
| chewinggum | S = 0.5 image AUROC + 0.5 AUPRO | 0.9931102414 | 0.9931102414 | True |
| chewinggum | median latency recomputed from latency_ms | 14.105 | 14.105 | True |
| chewinggum | labels/kinds in scores equal proxy meta | 1 | 1 | True |
| chewinggum | bootstrap category index | 3 | 3 | True |
| chewinggum | bootstrap samples per metric | 2000 | 2000 | True |
| chewinggum | first 200 bootstrap image AUROCs re-derived from scores and the protocol seed | 0 | 2.220446049e-16 | True |
| chewinggum | pixel bootstrap medians near the exact pixel metrics (|diff| < 0.05; maps gone, so no exact re-derivation) | 0 | 0.001525074119 | True |
| fryum | image AUROC recomputed from proxy_scores.npz (sklearn) | 0.9755555556 | 0.9755555556 | True |
| fryum | image AP recomputed from proxy_scores.npz (sklearn) | 0.9879745344 | 0.9879745344 | True |
| fryum | S = 0.5 image AUROC + 0.5 AUPRO | 0.9777703009 | 0.9777703009 | True |
| fryum | median latency recomputed from latency_ms | 13.4461 | 13.4461 | True |
| fryum | labels/kinds in scores equal proxy meta | 1 | 1 | True |
| fryum | bootstrap category index | 4 | 4 | True |
| fryum | bootstrap samples per metric | 2000 | 2000 | True |
| fryum | first 200 bootstrap image AUROCs re-derived from scores and the protocol seed | 0 | 2.220446049e-16 | True |
| fryum | pixel bootstrap medians near the exact pixel metrics (|diff| < 0.05; maps gone, so no exact re-derivation) | 0 | 0.00335270502 | True |
| macaroni1 | image AUROC recomputed from proxy_scores.npz (sklearn) | 0.985462963 | 0.985462963 | True |
| macaroni1 | image AP recomputed from proxy_scores.npz (sklearn) | 0.9926412191 | 0.9926412191 | True |
| macaroni1 | S = 0.5 image AUROC + 0.5 AUPRO | 0.9838112895 | 0.9838112895 | True |
| macaroni1 | median latency recomputed from latency_ms | 27.52825 | 27.52825 | True |
| macaroni1 | labels/kinds in scores equal proxy meta | 1 | 1 | True |
| macaroni1 | bootstrap category index | 5 | 5 | True |
| macaroni1 | bootstrap samples per metric | 2000 | 2000 | True |
| macaroni1 | first 200 bootstrap image AUROCs re-derived from scores and the protocol seed | 0 | 2.220446049e-16 | True |
| macaroni1 | pixel bootstrap medians near the exact pixel metrics (|diff| < 0.05; maps gone, so no exact re-derivation) | 0 | 0.005231473828 | True |
| macaroni2 | image AUROC recomputed from proxy_scores.npz (sklearn) | 0.9453395062 | 0.9453395062 | True |
| macaroni2 | image AP recomputed from proxy_scores.npz (sklearn) | 0.9767619287 | 0.9767619287 | True |
| macaroni2 | S = 0.5 image AUROC + 0.5 AUPRO | 0.9537079929 | 0.9537079929 | True |
| macaroni2 | median latency recomputed from latency_ms | 27.1985 | 27.1985 | True |
| macaroni2 | labels/kinds in scores equal proxy meta | 1 | 1 | True |
| macaroni2 | bootstrap category index | 6 | 6 | True |
| macaroni2 | bootstrap samples per metric | 2000 | 2000 | True |
| macaroni2 | first 200 bootstrap image AUROCs re-derived from scores and the protocol seed | 0 | 2.220446049e-16 | True |
| macaroni2 | pixel bootstrap medians near the exact pixel metrics (|diff| < 0.05; maps gone, so no exact re-derivation) | 0 | 0.004665259317 | True |
| pcb1 | image AUROC recomputed from proxy_scores.npz (sklearn) | 0.8948148148 | 0.8948148148 | True |
| pcb1 | image AP recomputed from proxy_scores.npz (sklearn) | 0.9486467119 | 0.9486467119 | True |
| pcb1 | S = 0.5 image AUROC + 0.5 AUPRO | 0.9092625681 | 0.9092625681 | True |
| pcb1 | median latency recomputed from latency_ms | 27.5584 | 27.5584 | True |
| pcb1 | labels/kinds in scores equal proxy meta | 1 | 1 | True |
| pcb1 | bootstrap category index | 7 | 7 | True |
| pcb1 | bootstrap samples per metric | 2000 | 2000 | True |
| pcb1 | first 200 bootstrap image AUROCs re-derived from scores and the protocol seed | 0 | 2.220446049e-16 | True |
| pcb1 | pixel bootstrap medians near the exact pixel metrics (|diff| < 0.05; maps gone, so no exact re-derivation) | 0 | 0.0004202995218 | True |
| pcb2 | image AUROC recomputed from proxy_scores.npz (sklearn) | 0.8231481481 | 0.8231481481 | True |
| pcb2 | image AP recomputed from proxy_scores.npz (sklearn) | 0.9153157783 | 0.9153157783 | True |
| pcb2 | S = 0.5 image AUROC + 0.5 AUPRO | 0.8709620904 | 0.8709620904 | True |
| pcb2 | median latency recomputed from latency_ms | 27.48365 | 27.48365 | True |
| pcb2 | labels/kinds in scores equal proxy meta | 1 | 1 | True |
| pcb2 | bootstrap category index | 8 | 8 | True |
| pcb2 | bootstrap samples per metric | 2000 | 2000 | True |
| pcb2 | first 200 bootstrap image AUROCs re-derived from scores and the protocol seed | 0 | 2.220446049e-16 | True |
| pcb2 | pixel bootstrap medians near the exact pixel metrics (|diff| < 0.05; maps gone, so no exact re-derivation) | 0 | 0.0007198534377 | True |
| pcb3 | image AUROC recomputed from proxy_scores.npz (sklearn) | 0.840462963 | 0.840462963 | True |
| pcb3 | image AP recomputed from proxy_scores.npz (sklearn) | 0.9283086992 | 0.9283086992 | True |
| pcb3 | S = 0.5 image AUROC + 0.5 AUPRO | 0.8840945515 | 0.8840945515 | True |
| pcb3 | median latency recomputed from latency_ms | 27.5676 | 27.5676 | True |
| pcb3 | labels/kinds in scores equal proxy meta | 1 | 1 | True |
| pcb3 | bootstrap category index | 9 | 9 | True |
| pcb3 | bootstrap samples per metric | 2000 | 2000 | True |
| pcb3 | first 200 bootstrap image AUROCs re-derived from scores and the protocol seed | 0 | 2.220446049e-16 | True |
| pcb3 | pixel bootstrap medians near the exact pixel metrics (|diff| < 0.05; maps gone, so no exact re-derivation) | 0 | 0.006810615825 | True |
| pcb4 | image AUROC recomputed from proxy_scores.npz (sklearn) | 0.8890740741 | 0.8890740741 | True |
| pcb4 | image AP recomputed from proxy_scores.npz (sklearn) | 0.9485339815 | 0.9485339815 | True |
| pcb4 | S = 0.5 image AUROC + 0.5 AUPRO | 0.9021241477 | 0.9021241477 | True |
| pcb4 | median latency recomputed from latency_ms | 27.63065 | 27.63065 | True |
| pcb4 | labels/kinds in scores equal proxy meta | 1 | 1 | True |
| pcb4 | bootstrap category index | 10 | 10 | True |
| pcb4 | bootstrap samples per metric | 2000 | 2000 | True |
| pcb4 | first 200 bootstrap image AUROCs re-derived from scores and the protocol seed | 0 | 2.220446049e-16 | True |
| pcb4 | pixel bootstrap medians near the exact pixel metrics (|diff| < 0.05; maps gone, so no exact re-derivation) | 0 | 0.001561672396 | True |
| pipe_fryum | image AUROC recomputed from proxy_scores.npz (sklearn) | 0.9987654321 | 0.9987654321 | True |
| pipe_fryum | image AP recomputed from proxy_scores.npz (sklearn) | 0.9994152047 | 0.9994152047 | True |
| pipe_fryum | S = 0.5 image AUROC + 0.5 AUPRO | 0.991580729 | 0.991580729 | True |
| pipe_fryum | median latency recomputed from latency_ms | 13.3381 | 13.3381 | True |
| pipe_fryum | labels/kinds in scores equal proxy meta | 1 | 1 | True |
| pipe_fryum | bootstrap category index | 11 | 11 | True |
| pipe_fryum | bootstrap samples per metric | 2000 | 2000 | True |
| pipe_fryum | first 200 bootstrap image AUROCs re-derived from scores and the protocol seed | 0 | 1.110223025e-16 | True |
| pipe_fryum | pixel bootstrap medians near the exact pixel metrics (|diff| < 0.05; maps gone, so no exact re-derivation) | 0 | 0.004095145374 | True |
| all | selection mean S equals the mean of the 12 per-category S | 0.9330700044 | 0.9330700044 | True |
| all | selection 95% CI re-derived from the 12 bootstrap files (lower) | 0.9262644785 | 0.9262644785 | True |
| all | selection 95% CI re-derived from the 12 bootstrap files (upper) | 0.9402163192 | 0.9402163192 | True |
| all | selection latency = median of the 12 category medians | 27.341075 | 27.341075 | True |

Pixel metrics (pixel AUROC, pixel AP, AUPRO) cannot be recomputed exactly, because the anomaly maps they came from were deleted after the metric step. They are checked only for internal plausibility: the medians of their saved bootstrap samples lie close to the recorded exact values, and the recorded histogram-binning self-checks passed (`binning.ok` true, maximum difference ≤ 1e-4, in every category).

## Discrepancies found

- none
- **Documentation note, not a data discrepancy:** `HANDOFF_ANTIGRAVITY.md` (written 11:19) describes the earlier amendment-2 plan (72 fits). The binding protocol is amendment 3 (12 fits); the run matches amendment 3.
