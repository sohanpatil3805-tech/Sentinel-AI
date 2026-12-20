# Improvement research: capsules and PCB categories (especially small, low-contrast defects)

**Scope:** a literature-based study of how the frozen stage-3 baseline might be improved on its weakest categories. It is a research document only. Nothing here was implemented or run, and no official test data was accessed.

**Frozen baseline:**
- **Method:** PatchCore with a ResNet18 backbone, layers 2+3 (384 dims), 3×3 neighbourhood pooling, a 10% greedy coreset, the maximum patch nearest-neighbour image score and a 256×256 input.
- **Proxy results:** mean proxy S 0.9331, but capsules (image AUROC 0.70) and pcb1–4 (0.82–0.89) are weak.
- **Weakest defect type:** synthetic spot defects, at 0.50 in capsules and 0.64–0.77 in pcb1–4 (`results_validation/audit_stage3/`).

**Labels used throughout:**
- **[Verified fact]** is from this project's own artifacts.
- **[Literature]** is supported by a cited source, whose verification status is listed in §7.
- **[Hypothesis]** is the author's own reasoning, not tested.
- **[Recommendation]** is a proposal.
- **[Unverified]** could not be checked.

**On the published numbers below:**
- **They are not comparable to the proxy S.** They are official test-set results from other groups, while this project's numbers are synthetic-proxy results.
- **The project's model is less standard than the published ones.** No verified source reports PatchCore with ResNet18 on VisA.

## 1. Diagnosis: what the project's artifacts show

All of the following is **[Verified fact]**, from `results_validation/audit_stage3/`:

1. **Score overlap.** In the weak categories the normal and synthetic-defect image scores overlap heavily: d′ is 0.8 for capsules and 1.3–1.5 for the PCBs, against 2.2–4.2 for the other seven categories.
2. **Visibility drives the score.** Image score rises with defect visibility (Spearman ρ of score against change × √area: 0.62–0.85). Spot defects have the lowest intensity change of all types, 34–50 grey levels.
3. **Capsules normals score high.** Their scores are high and uniform (median 2.10, against 0.93–1.46 elsewhere), and their images vary the most between images (14–17 freely arranged capsules).
4. **PCB false alarms show natural variation.** The highest-scoring PCB normals include visible variation: debris on the background, and a board rotated by 180°.
5. **Localisation degrades less than detection.** Pixel metrics are much less affected than image metrics: pixel AUROC is 0.955–0.990 in the weak categories. This suggests that much of the weakness lies in how patch scores become an image score, and in contrast and resolution, rather than in total localisation failure. This interpretation is **[Hypothesis]**.

**Published context [Literature]:**
- The VisA authors call the multi-instance subsets (capsules, candle, macaroni) "the most difficult cases", and the PCBs "relatively easier" than those (Zou et al. 2022, App. D).
- PaDiM scores 65.8 image AU-ROC on capsules in the VisA paper (Table 7).
- Santos et al. (2023) note that VisA defects are "generally much smaller than in MVTec AD".

## 2. Published VisA baselines (official test sets, other groups; context only)

| Method | Source | Backbone / resolution | Image AUROC | Pixel AUROC | AUPRO@0.3 |
|---|---|---|---|---|---|
| PatchCore | Zou et al. 2022 (VisA paper), Table 6 | WRN-50, resolution not stated | 92.4 | 98.4 | not reported |
| PatchCore | Batzner et al. 2024 (EfficientAD), Tables 2 and 12 | WRN-101, 1% coreset, 224 px | 94.3 | not found | 79.7 |
| PatchCore (anomalib) | Baitieva et al. 2025, Table 4 | WRN-50-2, layers 2+3, coreset 0.1, 256 px, no crop | 90.3 | not reported | 86.3 |
| PaDiM | Zou et al. 2022, Tables 2/7/8 | ResNet-50 | 87.8 | 93.1 | not reported |
| EfficientAD-S / -M | Batzner et al. 2024 | PDN, 256 px | 97.5 / 98.1 | not found | 93.1 / 94.0 |
| AnomalyDINO-S (full-shot) | Damm et al. 2025, Table 5 | DINOv2 ViT-S, 448 / 672 px | 97.2 / 97.6 | 98.7 / 98.8 | 95.0 / 96.1 |
| RD4AD (anomalib) | Baitieva et al. 2025, Table 4 | WRN-50, 256 px | 95.0 | — | 91.5 |

**What these rows show [Literature]:** published PatchCore image AUROC on VisA spans 90.3–94.3, depending on implementation, backbone, resolution and crop. The setup closest to this project's is the anomalib PatchCore at 256 px in Baitieva et al. (2025), but it uses WRN-50 and not ResNet18.

## 3. Candidate approaches

Each candidate is assessed on the questions the task requires.

### 3.1 Image-score aggregation: max → top-k mean, or the PatchCore reweighting (Eq. 7)

- **Evidence:**
  - **[Literature]** On VisA, AnomalyDINO's mean of the top-1% patch distances beats the maximum at every shot count. For example, at 1 shot it scores 85.6 against 80.5 for the maximum of the smoothed map and 82.4 for the maximum of the raw distances. At 16 shots it scores 93.8 against 90.5 and 91.6 (Damm et al. 2025, Table 10).
    - This was measured in the few-shot setting with DINOv2 features; transfer to full-shot ResNet18 is **[Unverified]**.
  - **[Literature]** PatchCore's Eq. 7 reweighting is described as "more robust than just the maximum patch distance", but no ablation is reported (Roth et al. 2022).
    - b is not given in the paper. The anomalib configuration uses 9 neighbours (Baitieva et al. 2025), as does this project's `reweighted_image_scores` (b = 9).
    - Santos et al. (2023) report a "small improvement" of 1-NN over the reweighting, also without an ablation.
- **Expected benefit [Hypothesis]:**
  - top-k averaging reduces the effect of a single unusual normal patch (clutter, debris, pose) on the normal image's score;
  - reweighting down-weights scores whose nearest neighbour lies in a sparse region of the bank.
  - Both address the high-normal-score problem seen in capsules and PCB false alarms.
- **Risks:**
  - top-k averaging can dilute a defect that covers fewer than k patches. With 1% of a 32×32 grid, k ≈ 10 patches, while small spot defects cover about 1–3 patches at stride 8;
  - the effect may be mixed across categories.
- **Cost:**
  - no new fit; it only rescores the proxy with the **existing 12 checkpoints**, at 13–28 ms per image (model-side);
  - memory is unchanged (process commit ≤ 2.8 GB);
  - about 15–20 min for 12 categories, including the metric steps (estimate from the stage-3 step times).
- **Protocol compatibility:** the maps are unchanged, so pixel AUROC, pixel AP and AUPRO are identical by construction, and only image metrics change. The `reweighted` path already exists in the code. Top-k needs a small new scoring function (approval needed).
- **Leakage risk:** low. Proxy only, but any choice made on the proxy must be pre-registered (§5).
- **Fair evaluation:** paired with the baseline on the same proxy images and the same banks.

### 3.2 Higher input resolution, for example 384×384 with ResNet18

- **Evidence:**
  - **[Literature]** On VisA, PatchCore localisation (AUHPROC) rises from 34.6 at 0.5× to 45.5 / 50.2 / 53.0 at 1.0× / 1.5× / 2.0× input scale. The authors name resolution, with the backbone, as the most important hyperparameter, with a larger effect on VisA than on MVTec (Santos et al. 2023, Table 6).
  - **[Literature]** In anomalib PatchCore over the RIADs, BTAD and VAD datasets, mean image AUROC rises from 91.6 at 256 to 94.1 at 512. The gains come in small-defect datasets, not in large-defect ones (Baitieva et al. 2025). VisA was not part of that ablation.
  - **[Literature]** PatchCore on MVTec: segmentation improves "consistently" with resolution, while detection saturates (Roth et al. 2022, App. C.3).
- **Expected benefit [Hypothesis]:** at 256 px the layer-2 grid has stride 8, so a median spot defect of about 130–165 px covers about 2 grid cells. At 384 px the same defect covers about 2.25× more cells, improving the signal-to-clutter ratio for small, low-contrast defects. This applies most to the PCBs.
- **Risks:**
  - more patches means more normal variation per image, so a higher maximum normal score;
  - the coreset time grows about quadratically;
  - the proxy must be regenerated at the new resolution, which changes the measuring instrument (see §5).
- **Cost (estimate, scaled from stage-3 measurements):**
  - patches ×2.25;
  - greedy coreset time ∝ N·M, about ×5: about 12 min per 815-image category, about 1.7 h of fitting for 12 categories;
  - bank about 2.6 GB on disk in total;
  - projected features about 0.46 GB on the GPU for the largest category;
  - process commit estimated at 3.3–3.8 GB (**unverified**: no measurement at 384 exists);
  - latency estimated at 60–120 ms per image (the NN search grows about ×5);
  - VRAM under 1.5 GB (estimate).
- **Protocol compatibility:** it needs a 384-px training cache (about 3.4 GB) and a 384-px proxy, which is a new generator setting and a protocol amendment.
- **Leakage risk:** low (training normals only).
- **Fair evaluation:** evaluate baseline and candidate on the **same** 384-px proxy. The baseline sees the 384 images downscaled to its 256 input, and its maps are upsampled to 384 for the pixel metrics.

### 3.3 Backbone: WideResNet-50 (PatchCore's default)

- **Evidence:**
  - **[Literature]** The PatchCore paper uses WRN-50 and reports results "mostly stable" across ResNet50, WRN50, R101, WRN101 and ResNeXt101, but it does not test ResNet18 (Roth et al. 2022, Table S6).
  - **[Literature]** On MVTec, anomalib PatchCore scores 0.973 image AUROC with R18 and 0.980 with WRN-50. For its capsule category the gap is larger: 0.965 against 0.982 (anomalib model README).
  - **[Literature]** Santos et al. (2023): ImageNet accuracy does not predict anomaly-detection performance, and the best backbone varies by category.
  - **No verified VisA R18-vs-WRN50 comparison exists.**
- **Expected benefit [Hypothesis]:** a modest gain, plausibly larger for capsules.
- **Risks:**
  - memory is the main risk on this laptop: the trial measured 3.9–4.4 GB of commit for WRN-50 PatchCore before a memory fix;
  - the bank for 12 categories is about 4.7 GiB (estimate: bank patches × 1536 × 4 bytes);
  - latency is about 3× (trial: 40–82 ms).
- **Cost (estimate):** about 22 min of fitting (trial-based) and about 40 min in total for 12 categories; about 4.9 GB of disk; commit about 3.6–3.9 GB, close to the per-step gate on this machine (review F-10).
- **Protocol compatibility:** it is a new configuration and needs an amendment.
- **Leakage risk:** low.
- **Fair evaluation:** as in §3.2, on the same proxy.

### 3.4 Self-supervised ViT features: DINOv2 ViT-S/14, AnomalyDINO-style

- **Evidence:**
  - **[Literature]** Full-shot VisA results: 97.2 / 97.6 image AUROC and 95.0 / 96.1 AUPRO at 448 / 672 px (Damm et al. 2025, Table 5).
  - **[Literature]** DINOv2 beats ImageNet-supervised ViTs by at least 4 AUROC points on MVTec and VisA (Damm et al. 2025, App. C.4).
  - **[Literature]** PCA-based foreground masking "significantly" helps capsules, macaroni1/2 and pcb1–4. Without masking, capsules scores rise "for the wrong reason" from background noise.
  - **[Literature]** Rotation augmentation hurts pcb1–3.
- **Expected benefit:** potentially the largest of all candidates, by published numbers.
- **Risks:**
  - new weights must be downloaded (about 85 MB for ViT-S; not authorized now) and new feature-extraction code written;
  - the masking design is specific to DINOv2;
  - the bank grows at 448/672 px.
- **Cost [Literature]:** 0.043–0.141 s per image on an A40 at 224–896 px (Damm et al. 2025, Table 9c). Full-shot bank building took 93.7 s per category on an A40. Laptop cost and commit are **[Unverified]**.
- **Protocol compatibility:** a new method family; it needs an amendment plus approval for the download and the code.
- **Leakage risk:** low (training normals only). DINOv2 was pretrained on LVD-142M, which is not VisA. Whether the pretraining data contains any VisA images is **[Unverified]**.
- **Fair evaluation:** same proxy, same metrics. A larger engineering change than §3.1–3.3.

### 3.5 Foreground masking for CNN features (multi-instance categories)

- **Evidence:** **[Literature]** AnomalyDINO (above). Masking with CNN features in PatchCore is **[Unverified]**.
- **Expected benefit:** ignoring background patches removes one source of high normal scores in capsules and macaroni.
- **Risks:**
  - a defect at an object's edge or on the background (for example misplacement) can be masked out;
  - the project's own colour-distance foreground already fails on capsules (6 of 54 held-out images fall back to the whole image), so a reliable mask is itself an open problem.
- **Cost:** CPU only and cheap.
- **Leakage risk:** low, but designing the mask by inspecting proxy results would be tuning on the proxy.
- **Recommendation:** defer until a validated mask exists.

### 3.6 A better synthetic-defect proxy (generator v4)

- **Evidence:**
  - **[Verified fact]** The stage-3 review recorded capsules foreground and shadow/hole caveats. A plane-fit background rule was tested and fixed the capsules fallbacks (`protocol/AMENDMENT_2.md`).
  - **[Literature]** Synthetic anomalies are a standard training signal (CutPaste: Li et al. 2021; DRAEM: Zavrtanik et al. 2021), but how well proxy rankings agree with real defects is not established.
- **Effect:** this improves the *measurement*, not the model.
- **Recommendation:** treat it separately. A model experiment should not change the generator at the same time, or the two effects are confounded.

### 3.7 Training-based methods: EfficientAD, SimpleNet, RD4AD, PNI, DRAEM

- **Evidence:**
  - **[Literature]** EfficientAD reaches 97.5–98.1 image AUROC on VisA at 256 px, with 2.2–4.5 ms latency and 100–161 MB of GPU memory on an A6000 (Batzner et al. 2024).
  - **[Literature]** RD4AD (anomalib) reaches 95.0 on VisA (Baitieva et al. 2025).
  - **[Literature]** SimpleNet, PNI and the original RD4AD papers report no VisA results.
  - **[Literature]** EfficientAD is reported to be patented (Baitieva et al. 2025).
- **Risks:**
  - each needs a training loop, hyperparameters and many GPU hours;
  - each brings a larger tuning surface, and with it a larger risk of overfitting the proxy;
  - licensing (EfficientAD).
- **Recommendation:** out of scope for a small targeted experiment. They could be cited as context for stage-4 comparisons.

### 3.8 Threshold calibration

- **Evidence:**
  - **[Literature]** No verified method paper on calibrating thresholds without test data was found.
  - **[Literature]** F1-max, as reported by WinCLIP and Baitieva et al., uses an oracle threshold and is an upper bound, not a deployable threshold.
  - **[Literature]** AUPIMO (Bertoldo et al. 2024) is a metric, not a calibration method.
- **The protocol's rule:** the 99th percentile of the held-out normal scores is leakage-free, but it is estimated from only 45–90 images (review F-09).
- **[Recommendation]:**
  - keep the rule;
  - additionally report a bootstrap interval of the threshold computed over the held-out normals only;
  - never calibrate on test data or on proxy defects. Calibrating on proxy defects would tie the operating point to synthetic defects.

### 3.9 Domain-specific preprocessing: alignment and illumination normalisation

- **Evidence:**
  - **[Verified fact]** PCB normals vary in pose; for example, one held-out pcb1 normal is rotated by 180°.
  - **[Literature]** AnomalyDINO finds that rotation augmentation can hurt pcb1–3 by hiding bent connectors.
  - **[Literature]** PNI models position explicitly (Bae et al. 2023; no VisA results).
- **[Hypothesis]:**
  - registering PCB images to a canonical pose could reduce pose-induced false alarms;
  - but it is category-specific engineering, which the protocol forbids ("no per-category settings").
- **[Recommendation]:** not now.

## 4. Summary decision table

Effects are relative to the frozen baseline. Costs are estimates for 12 categories on this laptop.

| Candidate | Evidence strength for VisA weak categories | Expected benefit | New fits | Time | Disk | Commit risk | New code / downloads | Confounds measurement? | Recommendation |
|---|---|---|---|---|---|---|---|---|---|
| 3.1 Aggregation (top-1% mean, Eq. 7) | moderate (VisA few-shot, DINOv2) | small to moderate, image-level only | 0 | ~20 min | negligible | low (≤ 2.8 GB) | small scoring function | no | **include: cheapest, isolates one factor** |
| 3.2 Resolution 384 | moderate to strong (VisA, PatchCore) | moderate, mostly small defects | 12 | ~2–2.5 h | ~7 GB including caches | medium (3.3–3.8 GB, unverified) | resize parameter, 384 caches and proxy | yes, unless every arm uses one shared 384 proxy | **include, with a shared proxy** |
| 3.3 WRN-50 | weak for VisA (MVTec only) | small | 12 | ~40 min | ~4.9 GB | high (3.6–3.9 GB, at the gate) | none | no | defer, as an optional third arm |
| 3.4 DINOv2 ViT-S | strong (VisA full-shot) | potentially large | 12 | unknown | unknown | unknown | new weights and code | no | follow-up study, separate approval |
| 3.5 Foreground mask | moderate (DINOv2 only) | capsules and macaroni | 0–12 | low | low | low | new code, mask validation | risk of proxy tuning | defer |
| 3.6 Generator v4 | n/a (measurement) | better proxy validity | 0 | low | low | low | generator change | yes, by definition | separate study |
| 3.7 Training-based methods | strong (EfficientAD) | large | many | hours to days | moderate | unknown | large | no | out of scope |
| 3.8 Threshold reporting | n/a | better honesty, not accuracy | 0 | negligible | — | — | metric script | no | **include in stage 4** |
| 3.9 Alignment | weak | PCB pose | — | — | — | — | per-category code | — | not allowed by the protocol |

**Simplicity [Recommendation]:**
- Prefer 3.1 and 3.2, which each change one factor of the frozen baseline. They map directly onto the two diagnosed problems: high normal scores, and small, low-contrast defects.
- A more complex model (3.4, 3.7) is not assumed to be better on this hardware and protocol. The published numbers come from different setups.

## 5. Validation-leakage and fairness considerations for any next study

1. **Circularity.** The weak categories and hypotheses were identified on the seed-0 proxy, so testing improvements on the same proxy risks confirmation bias.
   - **[Recommendation]** Evaluate on a **fresh proxy** built with a different generator seed (for example seed 1) from the same held-out normals, and pre-register the arms and decision rules before building it.
   - The normals are still shared, so this is a partial, not a full, independent replication.
2. **One factor at a time:** each arm changes exactly one factor of the frozen baseline.
3. **Same images:** every arm is scored on the same proxy images and masks, with paired bootstrap resamples.
4. **Multiplicity:** with three or more comparisons, adjust the intervals (for example with Holm–Bonferroni).
5. **No test data:** the test data stays untouched. Any winner enters stage 4 only through an amendment made before stage 4.

## 6. Recommendations

1. **[Recommendation]** Run a small, pre-registered two-factor study, specified in `NEXT_EXPERIMENT_PROPOSAL.md`:
   - aggregation variants on the existing banks (no fits);
   - ResNet18 at 384 px (12 fits);
   - all on one fresh, shared 384-px proxy, with the frozen baseline rescored on it as the reference.
2. **[Recommendation]** Keep DINOv2/AnomalyDINO as the most promising follow-up. It needs approval for a weight download and new code.
3. **[Recommendation]** Report the limitations openly. All published VisA numbers are full-test-set results under different protocols, and none uses ResNet18.

## 7. References

Verification levels:
- **V-full:** full text read.
- **V-meta:** metadata checked (arXiv, Crossref or official repository).

1. Roth, K., Pemula, L., Zepeda, J., Schölkopf, B., Brox, T., Gehler, P. Towards Total Recall in Industrial Anomaly Detection. CVPR 2022, pp. 14298–14308. doi:10.1109/CVPR52688.2022.01392; arXiv:2106.08265. [V-full]
2. Defard, T., Setkov, A., Loesch, A., Audigier, R. PaDiM: A Patch Distribution Modeling Framework for Anomaly Detection and Localization. ICPR 2020 Workshops, LNCS, 2021, pp. 475–489. doi:10.1007/978-3-030-68799-1_35; arXiv:2011.08785. [V-full]
3. Cohen, N., Hoshen, Y. Sub-Image Anomaly Detection with Deep Pyramid Correspondences. arXiv:2005.02357, 2020. [V-meta; preprint, no peer-reviewed venue verified]
4. Zou, Y., Jeong, J., Pemula, L., Zhang, D., Dabeer, O. SPot-the-Difference Self-Supervised Pre-training for Anomaly Detection and Segmentation. ECCV 2022, LNCS, pp. 392–408. doi:10.1007/978-3-031-20056-4_23; arXiv:2207.14315; data https://github.com/amazon-science/spot-diff [V-full]
5. Bergmann, P., Fauser, M., Sattlegger, D., Steger, C. Uninformed Students: Student-Teacher Anomaly Detection with Discriminative Latent Embeddings. CVPR 2020. doi:10.1109/CVPR42600.2020.00424; arXiv:1911.02357. [V-full; PRO integrated up to 30% FPR]
6. Bergmann, P., Batzner, K., Fauser, M., Sattlegger, D., Steger, C. The MVTec Anomaly Detection Dataset. IJCV 129(4):1038–1059, 2021. doi:10.1007/s11263-020-01400-4. [V-meta]
7. Bergmann, P., Fauser, M., Sattlegger, D., Steger, C. MVTec AD — A Comprehensive Real-World Dataset for Unsupervised Anomaly Detection. CVPR 2019, pp. 9584–9592. doi:10.1109/CVPR.2019.00982. [V-meta]
8. Zavrtanik, V., Kristan, M., Skočaj, D. DRÆM – A Discriminatively Trained Reconstruction Embedding for Surface Anomaly Detection. ICCV 2021, pp. 8310–8319. doi:10.1109/ICCV48922.2021.00822. [V-meta]
9. Li, C.-L., Sohn, K., Yoon, J., Pfister, T. CutPaste: Self-Supervised Learning for Anomaly Detection and Localization. CVPR 2021, pp. 9659–9669. doi:10.1109/CVPR46437.2021.00954. [V-meta]
10. Batzner, K., Heckler, L., König, R. EfficientAD: Accurate Visual Anomaly Detection at Millisecond-Level Latencies. WACV 2024. doi:10.1109/WACV57701.2024.00020; arXiv:2303.14535. Page range differs between sources (127–137 or 128–138). [V-full]
11. Liu, Z., Zhou, Y., Xu, Y., Wang, Z. SimpleNet: A Simple Network for Image Anomaly Detection and Localization. CVPR 2023, pp. 20402–20411. doi:10.1109/CVPR52729.2023.01954. [V-full]
12. Deng, H., Li, X. Anomaly Detection via Reverse Distillation from One-Class Embedding. CVPR 2022, pp. 9727–9736. doi:10.1109/CVPR52688.2022.00951. [V-full]
13. Bae, J., Lee, J.-H., Kim, S. PNI: Industrial Anomaly Detection using Position and Neighborhood Information. ICCV 2023, pp. 6373–6383. doi:10.1109/ICCV51070.2023.00586. [V-full]
14. Jeong, J., Zou, Y., Kim, T., Zhang, D., Ravichandran, A., Dabeer, O. WinCLIP: Zero-/Few-Shot Anomaly Classification and Segmentation. CVPR 2023, pp. 19606–19616. doi:10.1109/CVPR52729.2023.01878. [V-full, appendix truncated]
15. Damm, S., Laszkiewicz, M., Lederer, J., Fischer, A. AnomalyDINO: Boosting Patch-based Few-Shot Anomaly Detection with DINOv2. WACV 2025, pp. 1319–1329. doi:10.1109/WACV61041.2025.00136; arXiv:2405.14529. [V-full]
16. Oquab, M., et al. DINOv2: Learning Robust Visual Features without Supervision. TMLR 2024. https://openreview.net/forum?id=a68SUt6zFt; arXiv:2304.07193. [V-meta]
17. Akcay, S., Ameln, D., Vaidya, A., Lakshmanan, B., Ahuja, N., Genc, U. Anomalib: A Deep Learning Library for Anomaly Detection. ICIP 2022, pp. 1706–1710. doi:10.1109/ICIP46576.2022.9897283. Benchmarks: https://github.com/openvinotoolkit/anomalib (MVTec only). [V-meta + README]
18. Bertoldo, J.P.C., Ameln, D., Vaidya, A., Akçay, S. AUPIMO: Redefining Visual Anomaly Detection Benchmarks with High Speed and Low Tolerance. BMVC 2024; arXiv:2401.01984. [V-meta]
19. Santos, J., Tran, T., Rippel, O. Optimizing PatchCore for Few/many-shot Anomaly Detection. arXiv:2307.10792, 2023 (preprint). [V-full]
20. Baitieva, A., Bouaouni, Y., Briot, A., Ameln, D., Khalfaoui, S., Akcay, S. Beyond Academic Benchmarks: Critical Analysis and Best Practices for Visual Industrial Anomaly Detection. arXiv:2503.23451, 2025 (venue not stated). [V-full]

**Unverified points:**
- the PatchCore value of b (not in the paper);
- the input resolution used by the VisA paper's baselines;
- the PatchCore backbone in WinCLIP's VisA runs;
- any VisA result for ResNet18 PatchCore;
- any source on low-contrast "spot" defects specifically;
- the full text of the MVTec IJCV and CVPR papers (metadata only).

**Sources:** citations were checked by a research sub-agent against arXiv, Crossref, CVF and official repositories on 2026-12-20. Numbers should be checked against the cited PDF tables before formal publication.
