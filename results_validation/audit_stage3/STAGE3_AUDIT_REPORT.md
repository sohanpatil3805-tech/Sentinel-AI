# Stage-3 audit: image-level error analysis of PatchCore ResNet18 on the VisA proxy-validation sets

**Everything in this report is PROXY VALIDATION:** held-out normal training images plus synthetic defects. None of it is a test result, and none of it measures performance on real industrial defects.

**How the audit was done:**
- It used existing stage-3 artifacts only.
- No model was trained, fitted, loaded or run. No anomaly map was recreated.
- No code, protocol or original artifact was changed, and no official VisA test data was accessed.
- Reproduce it with `scripts/audit_stage3.py` and then `scripts/write_reports.py`. Both run on the CPU, never import torch, and write only into this folder.

**Companion files:**
- `category_comparison.csv`: every number per category;
- `error_analysis.md`: category-by-category detail;
- `provenance_audit.md`: hashes, file checks and consistency checks;
- `warning_investigation.md`: the NumPy warning;
- `category_visualizations/`: figures;
- `audit_manifest.json`: checksums.

## 1. Experiment configuration and provenance

- **Protocol:** `protocol/protocol.json`, SHA-256 `0de167d3…ddba45`, which is amendment 3. It matches `protocol.sha256` and the expected value. The three preserved earlier versions (v1 frozen `579ad796…`, amendment 1 `cbdd99f6…`, amendment 2 `339f360a…`) all match their recorded hashes.
- **Code fingerprint** (run.py + src/**/*.py, 23 files): `e9f4302c…b503780`. It matches the expected value, and it is the hash recorded by every GPU step and every metric step.
- **Configuration**, identical in all 12 records and equal to the approved one:
  - PatchCore with a ResNet18 backbone (ImageNet, frozen), layers 2 and 3 (384 dims);
  - 3×3 neighbourhood average pooling;
  - greedy coreset with ratio 0.1, a 128-dim projection and 10 start points;
  - image score `nn` (maximum patch nearest-neighbour distance);
  - batch 8, NN chunk 64 MB;
  - maps bilinearly upsampled to 256 px with a σ = 4 Gaussian blur.
- **Scale:** one fit per category, 12 fits in total.
- **Run:** 2026-12-20, 12:35:41 to 13:05:00, about 29 min including the metric steps.
- **Environment:** Python 3.13.5, torch 2.11.0+cu128, CUDA 12.8, cuDNN 91900, NumPy 2.5.5, on an RTX 3050 6 GB Laptop GPU.
- **Artifacts:** all present for all 12 categories:
  - the run folder with `validation_inference.json`, `proxy_metrics.json`, `proxy_scores.npz`, `proxy_bootstrap.npz` and `log.txt`;
  - the checkpoint (1,169.5 MB in total; hashed, not loaded);
  - the proxy images, masks and meta.
- **No failures:** no `error.json` or `not_started.json` exists. The proxy content hash recorded at scoring time equals the hash of the files now.
- **What is absent by design:** the per-pixel anomaly maps (`proxy_maps_default.npy`), which the metric step deletes after computing the pixel metrics.

## 2. Dataset and proxy-validation method

- **Data roles:**
  - each model is fitted on 90% of the category's official training normals (seed 0);
  - the remaining 10% (the held-out normals) are never fitted on;
  - each held-out normal yields two synthetic defects (generator v3, seed 0), one of five types: scratch, spot, texture, cutpaste, missing.
- **Totals:** 864 held-out normals and 1,728 synthetic defects in 2,592 proxy images. That is 45, 54 or 90 normals per category.
- **Masks:** each mask is exactly the set of changed pixels. The audit confirmed for every defect that its image differs from its source normal only inside its mask.
- **Recorded proxy caveats** (amendments 2 and 3):
  - capsules: the foreground estimate covers only part of the capsules, and 6 of 54 held-out images fall back to whole-image placement;
  - fryum, macaroni2 and pcb3: some defects land on shadow or background pixels.
- **Metrics:** threshold-free.
  - image AUROC and AP;
  - pixel AUROC and AP;
  - AUPRO up to FPR 0.3, with 8-connected regions at 256 px;
  - S = ½·image AUROC + ½·AUPRO;
  - B = 2000 image-level bootstrap resamples, stratified by label, with seed `SeedSequence([0, category index])`.

## 3. Results for all 12 categories

The values below are exact point metrics. The 95% percentile intervals come from the saved bootstrap samples.

| Category | img AUROC [95% CI] | img AP | pix AUROC | pix AP [95% CI] | AUPRO [95% CI] | S [95% CI] | latency ms (median) |
|---|---|---|---|---|---|---|---|
| candle | 0.9999 [0.9997, 1.0000] | 1.0000 | 0.9963 | 0.4375 [0.366, 0.507] | 0.9878 [0.986, 0.989] | 0.9939 [0.993, 0.995] | 27.5 |
| capsules | **0.7016** [0.621, 0.778] | 0.8447 | 0.9548 | 0.3014 [0.222, 0.388] | 0.8040 [0.751, 0.854] | **0.7528** [0.698, 0.807] | 16.8 |
| cashew | 0.9884 [0.974, 0.998] | 0.9947 | 0.9945 | 0.4060 [0.340, 0.484] | 0.9791 [0.973, 0.985] | 0.9837 [0.974, 0.991] | 14.4 |
| chewinggum | 0.9998 [0.999, 1.000] | 0.9999 | 0.9967 | 0.3910 [0.319, 0.479] | 0.9865 [0.983, 0.990] | 0.9931 [0.991, 0.995] | 14.1 |
| fryum | 0.9756 [0.951, 0.993] | 0.9880 | 0.9955 | 0.4923 [0.402, 0.587] | 0.9800 [0.974, 0.986] | 0.9778 [0.964, 0.988] | 13.4 |
| macaroni1 | 0.9855 [0.974, 0.994] | 0.9926 | 0.9963 | 0.4334 [0.362, 0.512] | 0.9822 [0.979, 0.985] | 0.9838 [0.977, 0.989] | 27.5 |
| macaroni2 | 0.9453 [0.917, 0.969] | 0.9768 | 0.9911 | 0.3938 [0.322, 0.478] | 0.9621 [0.943, 0.977] | 0.9537 [0.933, 0.971] | 27.2 |
| pcb1 | 0.8948 [0.855, 0.932] | 0.9486 | 0.9856 | 0.4209 [0.351, 0.481] | 0.9237 [0.901, 0.946] | 0.9093 [0.882, 0.934] | 27.6 |
| pcb2 | **0.8231** [0.774, 0.870] | 0.9153 | 0.9883 | 0.4847 [0.413, 0.550] | 0.9188 [0.897, 0.939] | 0.8710 [0.839, 0.901] | 27.5 |
| pcb3 | 0.8405 [0.795, 0.886] | 0.9283 | 0.9890 | 0.4365 [0.361, 0.541] | 0.9277 [0.910, 0.945] | 0.8841 [0.856, 0.913] | 27.6 |
| pcb4 | 0.8891 [0.850, 0.925] | 0.9485 | 0.9872 | 0.4576 [0.386, 0.523] | 0.9152 [0.886, 0.942] | 0.9021 [0.873, 0.930] | 27.6 |
| pipe_fryum | 0.9988 [0.995, 1.000] | 0.9994 | 0.9949 | 0.3355 [0.270, 0.419] | 0.9844 [0.981, 0.988] | 0.9916 [0.988, 0.994] | 13.3 |
| **Unweighted mean of the 12 categories** | **0.9202** [0.9102, 0.9302] | 0.9614 [0.956, 0.967] | 0.9892 [0.9872, 0.9909] | 0.4159 [0.3976, 0.4417] | 0.9459 [0.9399, 0.9520] | **0.9331** [0.9263, 0.9402] | 22.0 (mean of medians) |

The CIs for image AP and pixel AUROC per category are in `category_comparison.csv`.

**Category means versus pooled metrics.**
- **Category means:** every mean above is unweighted. Each category counts once, as the protocol specifies, and the mean's interval averages the 12 categories within each paired bootstrap resample.
- **Pooled metric:** a pooled image AUROC over all 2,592 raw scores is 0.9046 (pooled AP 0.9523). It is shown only for contrast and is not a protocol metric. Score scales differ between categories (the normal median is 0.93 for candle but 2.10 for capsules), so pooling ranks images across categories that never compete in deployment.
- **Pixel metrics:** pooled pixel metrics cannot be computed, because the maps are gone.

**Selection check.**
- `selection.json` reports `p3_r0.1_nn` with mean S 0.93307 and 95% CI [0.92626, 0.94022].
- The audit reproduces both from the 12 per-category records and bootstrap files, exactly to 1e-12.
- This was the **only candidate** of the only family under amendment 3. The selection confirms the configuration; it did not compare it with any alternative, and nothing here shows that it beats other configurations.

**Consistency checks**, all passed with no inference (see `provenance_audit.md`):
- image AUROC and AP recomputed from the saved scores equal the recorded values;
- S equals ½·AUROC + ½·AUPRO;
- the median latency equals the median of the saved per-image latencies;
- the labels and defect types in the score files equal the proxy meta;
- the first 200 bootstrap image AUROCs re-derived from the scores and the protocol seed match the saved samples (error < 1e-9).

Pixel metrics can be checked only for plausibility: the bootstrap medians are close to the exact values, and the recorded binning self-checks passed.

## 4. Strongest and weakest categories

- **Strongest (by S):** candle 0.994, chewinggum 0.993 and pipe_fryum 0.992, then cashew, macaroni1, fryum and macaroni2. In the top three, at least 179/180, 89/90 and 89/90 synthetic defects score above every normal.
- **Weakest:** capsules 0.753, pcb2 0.871, pcb3 0.884, pcb4 0.902 and pcb1 0.909. These five categories are also the only ones with image AUROC below 0.90.
- **Gap from the image metric:** their AUPRO (0.80–0.93) is lower than in the strong categories, but the gap is larger for image AUROC.
- **Pipe_fryum and earlier test data:** pipe_fryum, one of the two categories whose test data the earlier trial already used, is also strong here. This has no bearing on the proxy results (section 11).

## 5. Image-level error analysis (method)

- **No threshold:** the saved data contain no classification threshold, and none is invented or tuned on the proxy. Errors are therefore described by rank:
  - **miss:** a synthetic defect that scores low relative to the category's normals, measured by the share of normals scoring at least as high;
  - **false alarm:** a normal that scores high relative to the synthetic defects.
- **Visibility measures** are computed directly from the proxy images: the mask area, and the mean absolute change against the source normal.
- **Figures:** they show only the input image, its source normal, the synthetic ground-truth mask and the mask's outline. **They are not prediction heatmaps or anomaly-map overlays.** The only model output shown is the saved image-level score.
- **Collections:** for each of the 9 inspected categories there are figures of the most confident misses, the most confident false alarms, rank-unambiguous detections and representative normals, plus a score-distribution plot. A cross-category overview is in `category_visualizations/all_categories_score_overview.png`.

## 6. Findings

### 6.1 Directly observed in the artifacts

1. **Overlap between normal and defect scores marks the weak categories.**
   - Separation d′ (difference of means over the pooled SD) is 0.80 for capsules and 1.27–1.52 for pcb1–4, against 2.23–4.18 for every other category.
   - Only 23% (capsules, 25/108) and 19–48% (PCBs) of the synthetic defects score above every normal, against 72–99% in every other category.
   - 14–30 defects per weak category score below the normal median. Every other category has 0, except macaroni2 with 9.
2. **Spot defects are the most frequently missed type in every weak category.**
   - Their image AUROC against all normals is 0.50 (capsules), 0.77 (pcb1), 0.64 (pcb2), 0.70 (pcb3) and 0.74 (pcb4).
   - Spot has the lowest median intensity change of the five types in all 12 categories, 34–50 grey levels.
   - Scratch is next weakest in the PCBs (0.75–0.87). It is the smallest type, at a median of 42–53 px.
   - Cutpaste, the largest type with a median of 237–460 px, is detected almost perfectly even in the PCBs (0.97–0.99), though less well in capsules (0.85).
   - Spot is also the weakest type in macaroni2 (0.79), cashew (0.95) and fryum (0.94).
3. **Score rises with defect visibility in every category:** the Spearman ρ between a defect's score and its change × √area is 0.62–0.85 everywhere. The most confident misses are typically small (12–100 px) or low-contrast (mean change 15–40) marks. In capsules they often sit at a capsule's edge among overlapping capsules (`capsules/confident_misses.png`).
4. **Capsules normals score uniformly high.**
   - The capsules normals have the highest median score of all categories (2.10, against 0.93–1.46 elsewhere) and the narrowest relative spread (CV 0.038).
   - Their images vary the most: the image-variation index is 23.4, against 3.9–18.2 for the others, since the 14–17 capsules lie in a different arrangement in every image.
   - Synthetic defects raise the image score only slightly above this level (defect median 2.16).
5. **The recorded capsules foreground fallback is not what drives the capsules misses.**
   - The 12 defects made on the 6 fallback images sit only slightly lower in the ranking than the others: a median share of 0.21 of normals scoring at least as high, against 0.17.
   - None of the six most confident capsules misses comes from a fallback image.
   - The caveat remains a limitation of the proxy, but the observed weakness is broad.
6. **The PCB false alarms include visible natural variation in normal images.**
   - pcb1's highest-scoring normal (#0, score 2.49, above 81% of its synthetic defects) shows a dark curl of debris on the background.
   - The second (#69) shows the board rotated 180°, with its pins at the top, and a black mark.
   - The highest-scoring normals of pcb2–4 and capsules show no obvious visible defect, only differences in position, rotation and arrangement.
7. **Some pcb3 misses lie partly off the board,** on the board edge or the green background (for example #265, a 12 px scratch, and #61, a 16 px "missing" patch). This is consistent with the recorded shadow and background placement caveat for pcb3.

### 6.2 Possible explanations (not proven by these artifacts)

- **Maximum-based image scoring.**
  - What it is: the image score is the maximum patch distance to the memory bank. A small, low-contrast defect therefore raises the image score only if its patch is more unusual than the most unusual normal patch in the image.
  - Why it could matter: in cluttered (capsules) or component-dense, variably posed (PCB) images, normal images plausibly contain many patches far from the bank, which raises the normal baseline (observations 4 and 6).
  - What would test it: the saved per-image scores cannot show which patch set the maximum. That needs the deleted maps.
- **Synthetic defect visibility at 256 px.** Spot defects alter colour by small amounts. On textured or high-contrast PCB components and specular capsules, they may be genuinely hard to see at this resolution. The figures suggest this, but they are not a perceptual measurement.
- **Coverage of the normal training set.** Natural variation (pose, rotation, debris) that is rare in the 90% fit split would appear as high-scoring normals. The audit cannot check this without comparing the held-out images with the fit images or the memory bank, so it remains a hypothesis.
- **Proxy realism.** Synthetic defects are a proxy: real VisA PCB and capsule defects may be easier or harder. Nothing here measures real-defect performance.

## 7. Why pixel AUROC (0.989) and pixel AP (0.416) differ so much

Both metrics come from the same per-pixel scores but weigh errors differently.

- **Extreme class imbalance.**
  - Synthetic-defect pixels are 0.14–0.20% of all proxy pixels per category, and about 0.2–0.3% even within the synthetic images.
  - This is computed from the masks in `category_comparison.csv: positive_pixel_fraction`.
  - The AP of a random ranking equals this positive fraction, about 0.002. The observed pixel AP of 0.30–0.49 is therefore roughly 150–250× chance.
- **AUROC normalises false positives by the huge number of normal pixels.**
  - A false-positive rate of 0.5% of normal pixels looks excellent on the ROC curve.
  - At a positive fraction of 0.2%, however, that same 0.5% means about 2.5 false-positive pixels for every true defect pixel, so precision is below 0.3.
  - AP averages precision over recall levels, so it is dominated by this effect. AUROC (ranking quality, which pixels rank above which) and AP (precision at each recall) answer different questions.
- **Plausible contributors to false-positive pixels, from the configuration (not verified, because the maps are gone):**
  - patch scores live on a 32×32 grid (8-px stride) and are bilinearly upsampled and blurred with σ = 4 px;
  - this spreads a defect's high score over a halo larger than a small mask (median defect area 91–146 px);
  - high-scoring normal regions (observation 6) also add normal pixels above the defect pixels.
- **AUPRO** (0.80–0.99) weighs each defect region equally and integrates only up to FPR 0.3, so it is far less sensitive to this precision effect than pixel AP.

**Detailed pixel-level error localisation cannot be performed in this audit,** because the original anomaly maps no longer exist and were deliberately not recreated.

## 8. Inference latency and resources (from existing records; no benchmark was run)

| | Range over the 12 categories | Notes |
|---|---|---|
| Fit time | 38–196 s (mean 109 s; 1,309 s in total) | ≥ 96% is the greedy coreset selection. It grows with the training-set size: 38–55 s for 405–488 images, 147–196 s for 810–815 images. pcb2 took 196 s, with the reason not recorded. |
| Memory bank | 41,472–83,456 patches × 384 dims; 60.8–122.2 MB (1,169 MB in total) | 10% of the training patches. |
| Median latency, batch 1 | 13.3–27.6 ms per image | It scales with the bank size: 13–17 ms for 41–50k patches, 27–28 ms for 83k. |
| GPU peak reserved | 244–380 MB (fit), 240–304 MB (scoring) | of 6,144 MB. Maximum GPU use in the run trace was 484 MiB. |
| GPU-step process peak | RAM 1,801–1,956 MB; commit 2,620–2,775 MB | |
| Metric step | 15–36 s; commit peak 862–1,368 MB | CPU only. |
| System | lowest free commit 1,461 MB at 13:01:20 (pcb4 GPU step); lowest available RAM 3,684 MB | No failure. |

**What the latency covers:** host-to-device copy, the ResNet18 forward pass, the nearest-neighbour search, map upsampling and blur, and the copy back, at batch size 1 on already-decoded 256 px images.

**What it does not cover:** JPEG decoding, resizing, data loading, batching effects, thresholding, visualisation and any application overhead. It is therefore **not** a production throughput figure.

**Implications for the RTX 3050 6 GB laptop GPU:**
- VRAM is not a constraint: under 0.4 GB is used.
- The binding constraint on this Windows machine is system commit. Each GPU process commits about 2.6–2.8 GB, and other applications drove free commit down to 1.46 GB during the run.
- Deployment on this laptop is feasible for one category model at a time.
- Real-time use would need measured end-to-end latency, including preprocessing, under an approved benchmark.

## 9. The NumPy warning

In brief (details in `warning_investigation.md`):
- **Cause:** the proxy images are opened as a read-only memory map, and `torch.from_numpy` wraps that memory without copying.
- **Effect on inputs:** `.to("cuda")` immediately copies the data to the GPU, and no operation writes to the input tensor.
- **Effect on metrics:** the cached proxy files are provably unchanged (the content hash equals the one recorded at scoring time), and the recorded metrics are consistent with the saved scores.
- **Verdict:** harmless in this read-only path.
- **Proposed fix:** copy each batch into writable memory (`np.array(images[s:s+b])`) in a future, approved revision. It was not applied.

## 10. Missing artifacts and limitations of this audit

- **Per-pixel anomaly maps:** absent for all 12 categories, as the metric step deletes them by design, and not recreated.
  - Consequence: no pixel-level error localisation, no heatmaps, no re-derivation of pixel AUROC, pixel AP or AUPRO.
  - It is also impossible to tell which patch produced each image score.
- **No classification threshold** is stored, so there are no binary error counts; errors are rank-based.
- **Visibility measures** (area, mean change) are simple pixel statistics, not perceptual or physical defect measures.
- **No other artifact is missing.** All 12 runs, checkpoints, score, metric and bootstrap files, and the proxy images, masks and metadata are present.
- **Stale documentation:** `HANDOFF_ANTIGRAVITY.md` still describes the earlier amendment-2 plan (72 fits). The binding protocol (amendment 3) and the run agree with each other.
- **Proxy caveats** (capsules foreground; shadows and holes in fryum, macaroni2 and pcb3) are recorded in the protocol and apply to every number here.

## 11. Historical test-data exposure (known limitation)

The project's earlier **trial** (before the protocol was frozen) evaluated the baseline methods on the **official test sets of pcb3 and pipe_fryum**. Its results are in `results/` and were not read for this audit.

- **Separation:** those trial test metrics are a separate result set and are not combined with, compared against or averaged into the stage-3 proxy metrics here.
- **Scope of the isolation claim:** stage 3 itself read only `cache/train_only/` and `cache/proxy_256/`, and this audit accessed no test data. The project's full history is not test-data isolated, however, because pcb3 and pipe_fryum test results were seen in the trial.
- **For stage 4:** the protocol therefore requires reporting stage-4 results both over all 12 categories and over the 10 untouched categories.

## 12. Conclusions

1. **Provenance:** the stage-3 experiment is complete and consistent with its protocol (amendment 3) and code fingerprint. All 12 fits used exactly the approved configuration, and the recorded proxy metrics and the selection result are reproducible from the saved files.
2. **Overall proxy performance:** PatchCore R18 reaches a mean proxy S of 0.933 [0.926, 0.940], with image AUROC 0.920 and AUPRO 0.946.
   - Performance is high and stable for 7 categories.
   - It is markedly weaker for capsules and the four PCBs, where normal and synthetic-defect image scores overlap substantially.
3. **The misses** are concentrated on low-contrast spot defects and small scratches. Defect visibility is strongly associated with the image score.
4. **Pixel metrics:** a high pixel AUROC with a moderate pixel AP is what extreme pixel imbalance produces. It is not evidence of a scoring error.
5. **What this is not:** these are proxy results. They do not establish test-set or real-world industrial performance.

## 13. Recommendations for future work

Each of these would need its own approved protocol amendment or stage; none was done here.

1. **Keep the anomaly maps:** in future evaluation runs, store the maps (for example float16 and compressed, about 35 MB per 270 images) so pixel-level error localisation is possible.
2. **Fix the warning:** apply the batch-copy fix in `warning_investigation.md` in a documented code revision.
3. **Improve the proxy:**
   - use the tested plane-fit background rule for capsules;
   - exclude shadow and hole pixels;
   - review the visibility of spot defects.

   Then report how proxy rankings agree with stage-4 test rankings, as the protocol already plans.
4. **Image-score aggregation:** only as a pre-registered proxy experiment and never tuned on test data, consider alternatives to the maximum patch score (for example the paper's reweighting, or top-k averaging). The capsules and PCB analysis suggests the maximum is sensitive to normal clutter, but this is unproven.
5. **Stage 4:** run the final test evaluation only after the user's explicit approval, and report the 10 untouched categories separately.
