# Stage-3 image-level error analysis (PROXY VALIDATION, not test results)

**Data:** saved image-level scores (`proxy_scores.npz`) of PatchCore R18 `p3_r0.1_nn` on each category's proxy set (`cache/proxy_256/`). Each set holds the held-out 10% of the official training normals plus two synthetic defects per normal (generator v3).

**No threshold is applied.** The saved data contains no classification threshold, and none is invented or tuned here. So "misses" and "false alarms" are defined by rank:
- a **miss** is a synthetic defect that scores low relative to the normals;
- a **false alarm** is a normal that scores high relative to the synthetic defects;
- a defect is **rank-unambiguously detected** when it scores above every normal;
- a normal is **rank-unambiguously normal** when it scores below every synthetic defect.

**Visibility measures** come from the proxy images themselves: each synthetic image differs from its source normal only inside its mask, which the audit script asserts for every defect.

**Not possible:** per-pixel anomaly maps were deleted by the stage-3 metric step and were not recreated, so this analysis is image-level only. Detailed pixel-level error localisation is not possible.

## Summary across categories

| Category | image AUROC | d′ | defects above all normals | defects below normal median | normal score CV | normal image variation | weakest defect type (AUROC) |
|---|---|---|---|---|---|---|---|
| candle | 0.9999 | 3.95 | 179/180 | 0 | 0.131 | 6.6 | spot (1.000) |
| capsules | 0.7016 | 0.80 | 25/108 | 30 | 0.038 | 23.4 | spot (0.502) |
| cashew | 0.9884 | 2.93 | 82/90 | 0 | 0.089 | 13.8 | spot (0.949) |
| chewinggum | 0.9998 | 4.18 | 89/90 | 0 | 0.061 | 15.0 | spot (0.999) |
| fryum | 0.9756 | 2.36 | 65/90 | 0 | 0.075 | 12.9 | spot (0.941) |
| macaroni1 | 0.9855 | 2.66 | 132/180 | 0 | 0.147 | 8.0 | texture (0.968) |
| macaroni2 | 0.9453 | 2.23 | 135/180 | 9 | 0.107 | 18.2 | spot (0.792) |
| pcb1 | 0.8948 | 1.51 | 35/180 | 16 | 0.109 | 17.1 | spot (0.769) |
| pcb2 | 0.8231 | 1.27 | 59/180 | 23 | 0.084 | 14.6 | spot (0.635) |
| pcb3 | 0.8405 | 1.35 | 87/180 | 27 | 0.071 | 10.0 | spot (0.698) |
| pcb4 | 0.8891 | 1.52 | 79/180 | 14 | 0.076 | 15.7 | spot (0.743) |
| pipe_fryum | 0.9988 | 3.51 | 89/90 | 0 | 0.092 | 3.9 | cutpaste (0.994) |

## Primary investigation categories

### capsules

- **Proxy images:** 162: 54 held-out normals and 108 synthetic defects (two per held-out normal).
- **Image AUROC** (recomputed from the saved scores): 0.7016.
- **Score distributions** (saved image score = maximum patch nearest-neighbour distance):
  - normals: min 1.967, q25 2.039, median 2.102, q75 2.137, max 2.297 (CV 0.038);
  - synthetic: min 1.983, q25 2.088, median 2.159, q75 2.291, max 3.045.
- **Separation d′:** 0.80 (difference of means over the pooled standard deviation).
- **Overlap** (rank-based; no threshold is applied):
  - 25/108 synthetic defects score above every normal (rank-unambiguous detections);
  - 2/54 normals score below every synthetic defect;
  - 83 synthetic defects lie inside the normal score range;
  - 30 synthetic defects score below the normal median.
- **Synthetic-defect visibility:**
  - median area 91 px; median mean absolute change 78.2 grey levels (versus the source normal);
  - Spearman ρ of score with area 0.42, with mean change 0.51, and with change × √area 0.67.
- **Natural variation of the held-out normals:** image-variation index 23.4 (mean absolute deviation from the category's median normal image, grey levels).
- **Foreground fallback** (whole-image placement): 6 held-out images, 12 defects.
  - Median share of normals at or above a defect: fallback defects 0.21, others 0.17.

| Defect type | n | AUROC vs all normals | median score | median share of normals ≥ it | below normal median | at or below max normal | median area px | median change |
|---|---|---|---|---|---|---|---|---|
| cutpaste | 22 | 0.847 | 2.353 | 0.00 | 3 | 9 | 237 | 73 |
| missing | 21 | 0.745 | 2.204 | 0.15 | 4 | 16 | 63 | 128 |
| scratch | 21 | 0.647 | 2.132 | 0.26 | 5 | 20 | 21 | 69 |
| spot | 22 | 0.502 | 2.085 | 0.54 | 12 | 22 | 126 | 37 |
| texture | 22 | 0.766 | 2.246 | 0.06 | 6 | 16 | 105 | 105 |

**Lowest-scoring synthetic defects (most confident misses).** The last column is the share of the category's held-out normals that score at least as high:

| proxy index | type | score | area px | mean change | source normal | normals ≥ it |
|---|---|---|---|---|---|---|
| 91 | spot | 1.983 | 256 | 31 | 90 | 96% |
| 16 | spot | 1.991 | 181 | 28 | 15 | 94% |
| 17 | texture | 1.997 | 192 | 69 | 15 | 94% |
| 151 | spot | 2.008 | 183 | 36 | 150 | 93% |
| 152 | texture | 2.008 | 55 | 64 | 150 | 93% |
| 134 | scratch | 2.009 | 21 | 59 | 132 | 91% |
| 65 | missing | 2.012 | 98 | 21 | 63 (fg fallback) | 89% |
| 113 | spot | 2.024 | 49 | 96 | 111 | 85% |

**Highest-scoring held-out normals (most confident false alarms).** The last column is the share of synthetic defects that score at or below them:

| proxy index | score | synthetic ≤ it |
|---|---|---|
| 33 | 2.297 | 77% |
| 84 | 2.289 | 75% |
| 159 | 2.274 | 74% |
| 0 | 2.234 | 67% |
| 57 | 2.228 | 62% |
| 69 | 2.226 | 61% |
| 54 | 2.210 | 59% |
| 78 | 2.209 | 59% |

Figures: `category_visualizations/capsules/` (score_distribution, confident_misses, confident_false_alarms, clearly_detected_synthetic, representative_normals).

### pcb1

- **Proxy images:** 270: 90 held-out normals and 180 synthetic defects (two per held-out normal).
- **Image AUROC** (recomputed from the saved scores): 0.8948.
- **Score distributions** (saved image score = maximum patch nearest-neighbour distance):
  - normals: min 1.186, q25 1.306, median 1.365, q75 1.416, max 2.490 (CV 0.109);
  - synthetic: min 1.248, q25 1.494, median 1.870, q75 2.380, max 3.371.
- **Separation d′:** 1.51 (difference of means over the pooled standard deviation).
- **Overlap** (rank-based; no threshold is applied):
  - 35/180 synthetic defects score above every normal (rank-unambiguous detections);
  - 3/90 normals score below every synthetic defect;
  - 145 synthetic defects lie inside the normal score range;
  - 16 synthetic defects score below the normal median.
- **Synthetic-defect visibility:**
  - median area 120 px; median mean absolute change 82.2 grey levels (versus the source normal);
  - Spearman ρ of score with area 0.51, with mean change 0.52, and with change × √area 0.77.
- **Natural variation of the held-out normals:** image-variation index 17.1 (mean absolute deviation from the category's median normal image, grey levels).
- **Foreground fallback** (whole-image placement): 0 held-out images, 0 defects.

| Defect type | n | AUROC vs all normals | median score | median share of normals ≥ it | below normal median | at or below max normal | median area px | median change |
|---|---|---|---|---|---|---|---|---|
| cutpaste | 36 | 0.993 | 2.507 | 0.01 | 0 | 18 | 344 | 94 |
| missing | 36 | 0.904 | 1.664 | 0.02 | 3 | 35 | 68 | 85 |
| scratch | 36 | 0.859 | 1.636 | 0.02 | 3 | 33 | 44 | 92 |
| spot | 36 | 0.769 | 1.484 | 0.07 | 9 | 36 | 165 | 42 |
| texture | 36 | 0.949 | 2.305 | 0.01 | 1 | 23 | 126 | 79 |

**Lowest-scoring synthetic defects (most confident misses).** The last column is the share of the category's held-out normals that score at least as high:

| proxy index | type | score | area px | mean change | source normal | normals ≥ it |
|---|---|---|---|---|---|---|
| 254 | spot | 1.248 | 73 | 32 | 252 | 97% |
| 118 | scratch | 1.276 | 51 | 52 | 117 | 88% |
| 149 | spot | 1.300 | 249 | 34 | 147 | 80% |
| 157 | spot | 1.302 | 31 | 26 | 156 | 78% |
| 209 | spot | 1.314 | 143 | 26 | 207 | 71% |
| 41 | missing | 1.316 | 84 | 67 | 39 | 69% |
| 119 | spot | 1.329 | 146 | 48 | 117 | 63% |
| 164 | spot | 1.334 | 41 | 41 | 162 | 61% |

**Highest-scoring held-out normals (most confident false alarms).** The last column is the share of synthetic defects that score at or below them:

| proxy index | score | synthetic ≤ it |
|---|---|---|
| 0 | 2.490 | 81% |
| 69 | 1.890 | 52% |
| 36 | 1.559 | 31% |
| 105 | 1.517 | 28% |
| 33 | 1.501 | 26% |
| 111 | 1.496 | 26% |
| 93 | 1.484 | 24% |
| 75 | 1.478 | 23% |

Figures: `category_visualizations/pcb1/` (score_distribution, confident_misses, confident_false_alarms, clearly_detected_synthetic, representative_normals).

### pcb2

- **Proxy images:** 270: 90 held-out normals and 180 synthetic defects (two per held-out normal).
- **Image AUROC** (recomputed from the saved scores): 0.8231.
- **Score distributions** (saved image score = maximum patch nearest-neighbour distance):
  - normals: min 1.121, q25 1.233, median 1.283, q75 1.355, max 1.796 (CV 0.084);
  - synthetic: min 1.184, q25 1.351, median 1.520, q75 1.915, max 2.764.
- **Separation d′:** 1.27 (difference of means over the pooled standard deviation).
- **Overlap** (rank-based; no threshold is applied):
  - 59/180 synthetic defects score above every normal (rank-unambiguous detections);
  - 7/90 normals score below every synthetic defect;
  - 121 synthetic defects lie inside the normal score range;
  - 23 synthetic defects score below the normal median.
- **Synthetic-defect visibility:**
  - median area 110 px; median mean absolute change 69.7 grey levels (versus the source normal);
  - Spearman ρ of score with area 0.56, with mean change 0.51, and with change × √area 0.75.
- **Natural variation of the held-out normals:** image-variation index 14.6 (mean absolute deviation from the category's median normal image, grey levels).
- **Foreground fallback** (whole-image placement): 0 held-out images, 0 defects.

| Defect type | n | AUROC vs all normals | median score | median share of normals ≥ it | below normal median | at or below max normal | median area px | median change |
|---|---|---|---|---|---|---|---|---|
| cutpaste | 36 | 0.969 | 1.957 | 0.00 | 1 | 10 | 460 | 87 |
| missing | 36 | 0.762 | 1.422 | 0.12 | 6 | 29 | 90 | 67 |
| scratch | 36 | 0.830 | 1.474 | 0.07 | 4 | 30 | 53 | 78 |
| spot | 36 | 0.635 | 1.339 | 0.30 | 11 | 35 | 144 | 40 |
| texture | 36 | 0.919 | 1.800 | 0.00 | 1 | 17 | 110 | 73 |

**Lowest-scoring synthetic defects (most confident misses).** The last column is the share of the category's held-out normals that score at least as high:

| proxy index | type | score | area px | mean change | source normal | normals ≥ it |
|---|---|---|---|---|---|---|
| 58 | spot | 1.184 | 71 | 23 | 57 | 92% |
| 205 | missing | 1.188 | 47 | 82 | 204 | 91% |
| 260 | spot | 1.198 | 151 | 31 | 258 | 89% |
| 208 | spot | 1.200 | 75 | 58 | 207 | 88% |
| 245 | spot | 1.202 | 53 | 49 | 243 | 87% |
| 209 | texture | 1.202 | 115 | 48 | 207 | 87% |
| 118 | spot | 1.208 | 163 | 46 | 117 | 86% |
| 55 | missing | 1.210 | 27 | 65 | 54 | 84% |

**Highest-scoring held-out normals (most confident false alarms).** The last column is the share of synthetic defects that score at or below them:

| proxy index | score | synthetic ≤ it |
|---|---|---|
| 51 | 1.796 | 67% |
| 141 | 1.583 | 56% |
| 129 | 1.583 | 55% |
| 249 | 1.523 | 51% |
| 156 | 1.519 | 50% |
| 123 | 1.493 | 47% |
| 78 | 1.485 | 46% |
| 144 | 1.458 | 43% |

Figures: `category_visualizations/pcb2/` (score_distribution, confident_misses, confident_false_alarms, clearly_detected_synthetic, representative_normals).

### pcb3

- **Proxy images:** 270: 90 held-out normals and 180 synthetic defects (two per held-out normal).
- **Image AUROC** (recomputed from the saved scores): 0.8405.
- **Score distributions** (saved image score = maximum patch nearest-neighbour distance):
  - normals: min 1.152, q25 1.267, median 1.317, q75 1.384, max 1.632 (CV 0.071);
  - synthetic: min 1.162, q25 1.408, median 1.598, q75 2.019, max 3.139.
- **Separation d′:** 1.35 (difference of means over the pooled standard deviation).
- **Overlap** (rank-based; no threshold is applied):
  - 87/180 synthetic defects score above every normal (rank-unambiguous detections);
  - 2/90 normals score below every synthetic defect;
  - 93 synthetic defects lie inside the normal score range;
  - 27 synthetic defects score below the normal median.
- **Synthetic-defect visibility:**
  - median area 124 px; median mean absolute change 80.9 grey levels (versus the source normal);
  - Spearman ρ of score with area 0.58, with mean change 0.49, and with change × √area 0.71.
- **Natural variation of the held-out normals:** image-variation index 10.0 (mean absolute deviation from the category's median normal image, grey levels).
- **Foreground fallback** (whole-image placement): 0 held-out images, 0 defects.

| Defect type | n | AUROC vs all normals | median score | median share of normals ≥ it | below normal median | at or below max normal | median area px | median change |
|---|---|---|---|---|---|---|---|---|
| cutpaste | 36 | 0.993 | 2.184 | 0.00 | 0 | 3 | 441 | 101 |
| missing | 36 | 0.904 | 1.745 | 0.00 | 3 | 14 | 98 | 102 |
| scratch | 36 | 0.747 | 1.437 | 0.11 | 9 | 28 | 44 | 69 |
| spot | 36 | 0.698 | 1.411 | 0.18 | 10 | 31 | 155 | 36 |
| texture | 36 | 0.862 | 1.659 | 0.00 | 5 | 17 | 126 | 80 |

**Lowest-scoring synthetic defects (most confident misses).** The last column is the share of the category's held-out normals that score at least as high:

| proxy index | type | score | area px | mean change | source normal | normals ≥ it |
|---|---|---|---|---|---|---|
| 265 | scratch | 1.162 | 12 | 86 | 264 | 98% |
| 101 | spot | 1.199 | 113 | 37 | 99 | 94% |
| 4 | spot | 1.202 | 269 | 26 | 3 | 93% |
| 169 | spot | 1.234 | 81 | 80 | 168 | 88% |
| 191 | spot | 1.236 | 131 | 30 | 189 | 88% |
| 61 | missing | 1.244 | 16 | 92 | 60 | 86% |
| 151 | missing | 1.247 | 40 | 109 | 150 | 83% |
| 95 | texture | 1.251 | 35 | 71 | 93 | 81% |

**Highest-scoring held-out normals (most confident false alarms).** The last column is the share of synthetic defects that score at or below them:

| proxy index | score | synthetic ≤ it |
|---|---|---|
| 234 | 1.632 | 52% |
| 216 | 1.575 | 49% |
| 57 | 1.569 | 48% |
| 222 | 1.515 | 43% |
| 45 | 1.510 | 42% |
| 36 | 1.498 | 38% |
| 192 | 1.488 | 37% |
| 18 | 1.475 | 35% |

Figures: `category_visualizations/pcb3/` (score_distribution, confident_misses, confident_false_alarms, clearly_detected_synthetic, representative_normals).

### pcb4

- **Proxy images:** 270: 90 held-out normals and 180 synthetic defects (two per held-out normal).
- **Image AUROC** (recomputed from the saved scores): 0.8891.
- **Score distributions** (saved image score = maximum patch nearest-neighbour distance):
  - normals: min 1.122, q25 1.184, median 1.223, q75 1.284, max 1.678 (CV 0.076);
  - synthetic: min 1.133, q25 1.349, median 1.614, q75 1.942, max 2.939.
- **Separation d′:** 1.52 (difference of means over the pooled standard deviation).
- **Overlap** (rank-based; no threshold is applied):
  - 79/180 synthetic defects score above every normal (rank-unambiguous detections);
  - 1/90 normals score below every synthetic defect;
  - 101 synthetic defects lie inside the normal score range;
  - 14 synthetic defects score below the normal median.
- **Synthetic-defect visibility:**
  - median area 124 px; median mean absolute change 73.5 grey levels (versus the source normal);
  - Spearman ρ of score with area 0.59, with mean change 0.46, and with change × √area 0.73.
- **Natural variation of the held-out normals:** image-variation index 15.7 (mean absolute deviation from the category's median normal image, grey levels).
- **Foreground fallback** (whole-image placement): 0 held-out images, 0 defects.

| Defect type | n | AUROC vs all normals | median score | median share of normals ≥ it | below normal median | at or below max normal | median area px | median change |
|---|---|---|---|---|---|---|---|---|
| cutpaste | 36 | 0.986 | 1.973 | 0.00 | 0 | 8 | 425 | 93 |
| missing | 36 | 0.912 | 1.611 | 0.02 | 2 | 20 | 88 | 99 |
| scratch | 36 | 0.867 | 1.467 | 0.02 | 3 | 27 | 42 | 71 |
| spot | 36 | 0.743 | 1.314 | 0.17 | 8 | 33 | 129 | 37 |
| texture | 36 | 0.937 | 1.757 | 0.00 | 1 | 13 | 150 | 70 |

**Lowest-scoring synthetic defects (most confident misses).** The last column is the share of the category's held-out normals that score at least as high:

| proxy index | type | score | area px | mean change | source normal | normals ≥ it |
|---|---|---|---|---|---|---|
| 23 | scratch | 1.133 | 25 | 48 | 21 | 99% |
| 220 | spot | 1.148 | 125 | 37 | 219 | 93% |
| 134 | missing | 1.158 | 34 | 100 | 132 | 90% |
| 250 | spot | 1.163 | 201 | 34 | 249 | 87% |
| 166 | scratch | 1.184 | 25 | 96 | 165 | 76% |
| 190 | spot | 1.187 | 45 | 29 | 189 | 70% |
| 92 | spot | 1.191 | 85 | 32 | 90 | 68% |
| 167 | spot | 1.194 | 279 | 34 | 165 | 67% |

**Highest-scoring held-out normals (most confident false alarms).** The last column is the share of synthetic defects that score at or below them:

| proxy index | score | synthetic ≤ it |
|---|---|---|
| 120 | 1.678 | 56% |
| 255 | 1.626 | 50% |
| 150 | 1.443 | 37% |
| 156 | 1.441 | 37% |
| 195 | 1.402 | 33% |
| 45 | 1.402 | 32% |
| 9 | 1.373 | 29% |
| 78 | 1.364 | 28% |

Figures: `category_visualizations/pcb4/` (score_distribution, confident_misses, confident_false_alarms, clearly_detected_synthetic, representative_normals).

## Representative stronger categories

### candle

- **Proxy images:** 270: 90 held-out normals and 180 synthetic defects (two per held-out normal).
- **Image AUROC** (recomputed from the saved scores): 0.9999.
- **Score distributions** (saved image score = maximum patch nearest-neighbour distance):
  - normals: min 0.797, q25 0.890, median 0.934, q75 1.011, max 1.527 (CV 0.131);
  - synthetic: min 1.519, q25 2.279, median 2.821, q75 3.239, max 4.203.
- **Separation d′:** 3.95 (difference of means over the pooled standard deviation).
- **Overlap** (rank-based; no threshold is applied):
  - 179/180 synthetic defects score above every normal (rank-unambiguous detections);
  - 89/90 normals score below every synthetic defect;
  - 1 synthetic defects lie inside the normal score range;
  - 0 synthetic defects score below the normal median.
- **Synthetic-defect visibility:**
  - median area 118 px; median mean absolute change 98.1 grey levels (versus the source normal);
  - Spearman ρ of score with area 0.28, with mean change 0.51, and with change × √area 0.79.
- **Natural variation of the held-out normals:** image-variation index 6.6 (mean absolute deviation from the category's median normal image, grey levels).
- **Foreground fallback** (whole-image placement): 0 held-out images, 0 defects.

| Defect type | n | AUROC vs all normals | median score | median share of normals ≥ it | below normal median | at or below max normal | median area px | median change |
|---|---|---|---|---|---|---|---|---|
| cutpaste | 36 | 1.000 | 2.386 | 0.00 | 0 | 0 | 342 | 47 |
| missing | 36 | 1.000 | 3.010 | 0.00 | 0 | 0 | 60 | 207 |
| scratch | 36 | 1.000 | 2.448 | 0.00 | 0 | 0 | 34 | 108 |
| spot | 36 | 1.000 | 2.436 | 0.00 | 0 | 1 | 146 | 43 |
| texture | 36 | 1.000 | 3.262 | 0.00 | 0 | 0 | 120 | 103 |

**Lowest-scoring synthetic defects (most confident misses).** The last column is the share of the category's held-out normals that score at least as high:

| proxy index | type | score | area px | mean change | source normal | normals ≥ it |
|---|---|---|---|---|---|---|
| 167 | spot | 1.519 | 295 | 20 | 165 | 1% |
| 32 | spot | 1.529 | 69 | 27 | 30 | 0% |
| 208 | cutpaste | 1.547 | 449 | 20 | 207 | 0% |
| 233 | scratch | 1.587 | 16 | 74 | 231 | 0% |
| 163 | cutpaste | 1.634 | 220 | 14 | 162 | 0% |
| 103 | cutpaste | 1.652 | 209 | 35 | 102 | 0% |
| 2 | spot | 1.721 | 33 | 46 | 0 | 0% |
| 257 | spot | 1.744 | 159 | 31 | 255 | 0% |

**Highest-scoring held-out normals (most confident false alarms).** The last column is the share of synthetic defects that score at or below them:

| proxy index | score | synthetic ≤ it |
|---|---|---|
| 108 | 1.527 | 1% |
| 159 | 1.419 | 0% |
| 183 | 1.270 | 0% |
| 174 | 1.239 | 0% |
| 129 | 1.211 | 0% |
| 123 | 1.209 | 0% |
| 9 | 1.174 | 0% |
| 168 | 1.174 | 0% |

Figures: `category_visualizations/candle/` (score_distribution, confident_misses, confident_false_alarms, clearly_detected_synthetic, representative_normals).

### chewinggum

- **Proxy images:** 135: 45 held-out normals and 90 synthetic defects (two per held-out normal).
- **Image AUROC** (recomputed from the saved scores): 0.9998.
- **Score distributions** (saved image score = maximum patch nearest-neighbour distance):
  - normals: min 1.261, q25 1.321, median 1.361, q75 1.404, max 1.741 (CV 0.061);
  - synthetic: min 1.598, q25 2.974, median 3.472, q75 3.906, max 5.223.
- **Separation d′:** 4.18 (difference of means over the pooled standard deviation).
- **Overlap** (rank-based; no threshold is applied):
  - 89/90 synthetic defects score above every normal (rank-unambiguous detections);
  - 44/45 normals score below every synthetic defect;
  - 1 synthetic defects lie inside the normal score range;
  - 0 synthetic defects score below the normal median.
- **Synthetic-defect visibility:**
  - median area 130 px; median mean absolute change 88.5 grey levels (versus the source normal);
  - Spearman ρ of score with area 0.19, with mean change 0.69, and with change × √area 0.77.
- **Natural variation of the held-out normals:** image-variation index 15.0 (mean absolute deviation from the category's median normal image, grey levels).
- **Foreground fallback** (whole-image placement): 0 held-out images, 0 defects.

| Defect type | n | AUROC vs all normals | median score | median share of normals ≥ it | below normal median | at or below max normal | median area px | median change |
|---|---|---|---|---|---|---|---|---|
| cutpaste | 18 | 1.000 | 3.197 | 0.00 | 0 | 0 | 326 | 67 |
| missing | 18 | 1.000 | 4.051 | 0.00 | 0 | 0 | 75 | 158 |
| scratch | 18 | 1.000 | 3.113 | 0.00 | 0 | 0 | 52 | 94 |
| spot | 18 | 0.999 | 3.356 | 0.00 | 0 | 1 | 155 | 45 |
| texture | 18 | 1.000 | 3.708 | 0.00 | 0 | 0 | 134 | 87 |

**Lowest-scoring synthetic defects (most confident misses).** The last column is the share of the category's held-out normals that score at least as high:

| proxy index | type | score | area px | mean change | source normal | normals ≥ it |
|---|---|---|---|---|---|---|
| 73 | spot | 1.598 | 127 | 19 | 72 | 2% |
| 1 | cutpaste | 1.875 | 105 | 22 | 0 | 0% |
| 35 | spot | 1.928 | 103 | 49 | 33 | 0% |
| 80 | spot | 2.006 | 81 | 26 | 78 | 0% |
| 125 | spot | 2.058 | 66 | 36 | 123 | 0% |
| 71 | scratch | 2.060 | 58 | 69 | 69 | 0% |
| 124 | scratch | 2.399 | 30 | 50 | 123 | 0% |
| 103 | spot | 2.593 | 69 | 22 | 102 | 0% |

**Highest-scoring held-out normals (most confident false alarms).** The last column is the share of synthetic defects that score at or below them:

| proxy index | score | synthetic ≤ it |
|---|---|---|
| 6 | 1.741 | 1% |
| 45 | 1.523 | 0% |
| 120 | 1.516 | 0% |
| 105 | 1.500 | 0% |
| 54 | 1.481 | 0% |
| 123 | 1.452 | 0% |
| 51 | 1.451 | 0% |
| 93 | 1.440 | 0% |

Figures: `category_visualizations/chewinggum/` (score_distribution, confident_misses, confident_false_alarms, clearly_detected_synthetic, representative_normals).

### cashew

- **Proxy images:** 135: 45 held-out normals and 90 synthetic defects (two per held-out normal).
- **Image AUROC** (recomputed from the saved scores): 0.9884.
- **Score distributions** (saved image score = maximum patch nearest-neighbour distance):
  - normals: min 1.210, q25 1.279, median 1.340, q75 1.416, max 1.733 (CV 0.089);
  - synthetic: min 1.394, q25 2.405, median 2.947, q75 3.559, max 4.784.
- **Separation d′:** 2.93 (difference of means over the pooled standard deviation).
- **Overlap** (rank-based; no threshold is applied):
  - 82/90 synthetic defects score above every normal (rank-unambiguous detections);
  - 30/45 normals score below every synthetic defect;
  - 8 synthetic defects lie inside the normal score range;
  - 0 synthetic defects score below the normal median.
- **Synthetic-defect visibility:**
  - median area 137 px; median mean absolute change 89.4 grey levels (versus the source normal);
  - Spearman ρ of score with area 0.31, with mean change 0.58, and with change × √area 0.80.
- **Natural variation of the held-out normals:** image-variation index 13.8 (mean absolute deviation from the category's median normal image, grey levels).
- **Foreground fallback** (whole-image placement): 0 held-out images, 0 defects.

| Defect type | n | AUROC vs all normals | median score | median share of normals ≥ it | below normal median | at or below max normal | median area px | median change |
|---|---|---|---|---|---|---|---|---|
| cutpaste | 18 | 0.995 | 3.102 | 0.00 | 0 | 2 | 324 | 49 |
| missing | 18 | 1.000 | 3.597 | 0.00 | 0 | 0 | 96 | 179 |
| scratch | 18 | 0.998 | 2.310 | 0.00 | 0 | 1 | 45 | 100 |
| spot | 18 | 0.949 | 2.387 | 0.00 | 0 | 5 | 183 | 42 |
| texture | 18 | 1.000 | 3.557 | 0.00 | 0 | 0 | 208 | 103 |

**Lowest-scoring synthetic defects (most confident misses).** The last column is the share of the category's held-out normals that score at least as high:

| proxy index | type | score | area px | mean change | source normal | normals ≥ it |
|---|---|---|---|---|---|---|
| 119 | spot | 1.394 | 191 | 31 | 117 | 33% |
| 44 | spot | 1.411 | 124 | 33 | 42 | 29% |
| 22 | spot | 1.435 | 197 | 28 | 21 | 18% |
| 29 | spot | 1.552 | 169 | 34 | 27 | 7% |
| 107 | cutpaste | 1.599 | 664 | 34 | 105 | 4% |
| 14 | spot | 1.706 | 120 | 47 | 12 | 4% |
| 35 | scratch | 1.721 | 25 | 79 | 33 | 4% |
| 32 | cutpaste | 1.724 | 98 | 28 | 30 | 4% |

**Highest-scoring held-out normals (most confident false alarms).** The last column is the share of synthetic defects that score at or below them:

| proxy index | score | synthetic ≤ it |
|---|---|---|
| 90 | 1.733 | 9% |
| 129 | 1.727 | 9% |
| 66 | 1.593 | 4% |
| 0 | 1.547 | 3% |
| 132 | 1.499 | 3% |
| 108 | 1.460 | 3% |
| 24 | 1.448 | 3% |
| 21 | 1.436 | 3% |

Figures: `category_visualizations/cashew/` (score_distribution, confident_misses, confident_false_alarms, clearly_detected_synthetic, representative_normals).

### pipe_fryum

- **Proxy images:** 135: 45 held-out normals and 90 synthetic defects (two per held-out normal).
- **Image AUROC** (recomputed from the saved scores): 0.9988.
- **Score distributions** (saved image score = maximum patch nearest-neighbour distance):
  - normals: min 0.912, q25 1.105, median 1.151, q75 1.241, max 1.413 (CV 0.092);
  - synthetic: min 1.325, q25 2.424, median 2.840, q75 3.402, max 4.324.
- **Separation d′:** 3.51 (difference of means over the pooled standard deviation).
- **Overlap** (rank-based; no threshold is applied):
  - 89/90 synthetic defects score above every normal (rank-unambiguous detections);
  - 40/45 normals score below every synthetic defect;
  - 1 synthetic defects lie inside the normal score range;
  - 0 synthetic defects score below the normal median.
- **Synthetic-defect visibility:**
  - median area 115 px; median mean absolute change 68.4 grey levels (versus the source normal);
  - Spearman ρ of score with area 0.11, with mean change 0.57, and with change × √area 0.62.
- **Natural variation of the held-out normals:** image-variation index 3.9 (mean absolute deviation from the category's median normal image, grey levels).
- **Foreground fallback** (whole-image placement): 0 held-out images, 0 defects.

| Defect type | n | AUROC vs all normals | median score | median share of normals ≥ it | below normal median | at or below max normal | median area px | median change |
|---|---|---|---|---|---|---|---|---|
| cutpaste | 18 | 0.994 | 2.781 | 0.00 | 0 | 1 | 427 | 58 |
| missing | 18 | 1.000 | 3.465 | 0.00 | 0 | 0 | 40 | 145 |
| scratch | 18 | 1.000 | 2.654 | 0.00 | 0 | 0 | 48 | 91 |
| spot | 18 | 1.000 | 2.622 | 0.00 | 0 | 0 | 88 | 40 |
| texture | 18 | 1.000 | 3.383 | 0.00 | 0 | 0 | 245 | 63 |

**Lowest-scoring synthetic defects (most confident misses).** The last column is the share of the category's held-out normals that score at least as high:

| proxy index | type | score | area px | mean change | source normal | normals ≥ it |
|---|---|---|---|---|---|---|
| 26 | cutpaste | 1.325 | 304 | 16 | 24 | 11% |
| 121 | spot | 1.709 | 81 | 20 | 120 | 0% |
| 14 | scratch | 1.794 | 58 | 58 | 12 | 0% |
| 53 | spot | 1.826 | 69 | 48 | 51 | 0% |
| 67 | scratch | 1.833 | 45 | 61 | 66 | 0% |
| 25 | texture | 1.837 | 109 | 31 | 24 | 0% |
| 134 | scratch | 1.873 | 38 | 63 | 132 | 0% |
| 131 | cutpaste | 1.881 | 270 | 37 | 129 | 0% |

**Highest-scoring held-out normals (most confident false alarms).** The last column is the share of synthetic defects that score at or below them:

| proxy index | score | synthetic ≤ it |
|---|---|---|
| 42 | 1.413 | 1% |
| 72 | 1.410 | 1% |
| 63 | 1.353 | 1% |
| 96 | 1.327 | 1% |
| 0 | 1.327 | 1% |
| 30 | 1.304 | 0% |
| 123 | 1.281 | 0% |
| 48 | 1.275 | 0% |

Figures: `category_visualizations/pipe_fryum/` (score_distribution, confident_misses, confident_false_alarms, clearly_detected_synthetic, representative_normals).

## Other categories (numbers only, no figures)

### fryum

- **Proxy images:** 135: 45 held-out normals and 90 synthetic defects (two per held-out normal).
- **Image AUROC** (recomputed from the saved scores): 0.9756.
- **Score distributions** (saved image score = maximum patch nearest-neighbour distance):
  - normals: min 1.278, q25 1.337, median 1.379, q75 1.444, max 1.830 (CV 0.075);
  - synthetic: min 1.395, q25 1.812, median 2.111, q75 2.449, max 3.087.
- **Separation d′:** 2.36 (difference of means over the pooled standard deviation).
- **Overlap** (rank-based; no threshold is applied):
  - 65/90 synthetic defects score above every normal (rank-unambiguous detections);
  - 27/45 normals score below every synthetic defect;
  - 25 synthetic defects lie inside the normal score range;
  - 0 synthetic defects score below the normal median.
- **Synthetic-defect visibility:**
  - median area 138 px; median mean absolute change 91.0 grey levels (versus the source normal);
  - Spearman ρ of score with area 0.46, with mean change 0.61, and with change × √area 0.80.
- **Natural variation of the held-out normals:** image-variation index 12.9 (mean absolute deviation from the category's median normal image, grey levels).
- **Foreground fallback** (whole-image placement): 0 held-out images, 0 defects.

| Defect type | n | AUROC vs all normals | median score | median share of normals ≥ it | below normal median | at or below max normal | median area px | median change |
|---|---|---|---|---|---|---|---|---|
| cutpaste | 18 | 1.000 | 2.561 | 0.00 | 0 | 0 | 337 | 120 |
| missing | 18 | 0.969 | 2.092 | 0.00 | 0 | 5 | 70 | 153 |
| scratch | 18 | 0.984 | 2.074 | 0.00 | 0 | 4 | 44 | 92 |
| spot | 18 | 0.941 | 1.802 | 0.02 | 0 | 10 | 180 | 50 |
| texture | 18 | 0.984 | 2.083 | 0.00 | 0 | 6 | 140 | 80 |

**Lowest-scoring synthetic defects (most confident misses).** The last column is the share of the category's held-out normals that score at least as high:

| proxy index | type | score | area px | mean change | source normal | normals ≥ it |
|---|---|---|---|---|---|---|
| 86 | spot | 1.395 | 293 | 27 | 84 | 40% |
| 38 | missing | 1.406 | 20 | 51 | 36 | 38% |
| 101 | spot | 1.445 | 116 | 44 | 99 | 22% |
| 26 | spot | 1.473 | 176 | 21 | 24 | 11% |
| 92 | scratch | 1.479 | 64 | 72 | 90 | 9% |
| 64 | spot | 1.494 | 414 | 31 | 63 | 9% |
| 107 | scratch | 1.502 | 36 | 83 | 105 | 9% |
| 43 | texture | 1.509 | 76 | 60 | 42 | 9% |

**Highest-scoring held-out normals (most confident false alarms).** The last column is the share of synthetic defects that score at or below them:

| proxy index | score | synthetic ≤ it |
|---|---|---|
| 132 | 1.830 | 28% |
| 33 | 1.681 | 17% |
| 0 | 1.636 | 16% |
| 54 | 1.547 | 12% |
| 30 | 1.479 | 4% |
| 66 | 1.461 | 3% |
| 126 | 1.458 | 3% |
| 111 | 1.455 | 3% |

### macaroni1

- **Proxy images:** 270: 90 held-out normals and 180 synthetic defects (two per held-out normal).
- **Image AUROC** (recomputed from the saved scores): 0.9855.
- **Score distributions** (saved image score = maximum patch nearest-neighbour distance):
  - normals: min 0.958, q25 1.041, median 1.092, q75 1.152, max 1.887 (CV 0.147);
  - synthetic: min 1.109, q25 1.850, median 2.420, q75 3.054, max 3.892.
- **Separation d′:** 2.66 (difference of means over the pooled standard deviation).
- **Overlap** (rank-based; no threshold is applied):
  - 132/180 synthetic defects score above every normal (rank-unambiguous detections);
  - 56/90 normals score below every synthetic defect;
  - 48 synthetic defects lie inside the normal score range;
  - 0 synthetic defects score below the normal median.
- **Synthetic-defect visibility:**
  - median area 135 px; median mean absolute change 83.5 grey levels (versus the source normal);
  - Spearman ρ of score with area 0.39, with mean change 0.68, and with change × √area 0.85.
- **Natural variation of the held-out normals:** image-variation index 8.0 (mean absolute deviation from the category's median normal image, grey levels).
- **Foreground fallback** (whole-image placement): 0 held-out images, 0 defects.

| Defect type | n | AUROC vs all normals | median score | median share of normals ≥ it | below normal median | at or below max normal | median area px | median change |
|---|---|---|---|---|---|---|---|---|
| cutpaste | 36 | 0.994 | 2.714 | 0.00 | 0 | 4 | 366 | 62 |
| missing | 36 | 1.000 | 3.179 | 0.00 | 0 | 0 | 100 | 192 |
| scratch | 36 | 0.992 | 2.037 | 0.00 | 0 | 13 | 25 | 97 |
| spot | 36 | 0.973 | 1.844 | 0.02 | 0 | 22 | 153 | 49 |
| texture | 36 | 0.968 | 2.473 | 0.00 | 0 | 9 | 171 | 77 |

**Lowest-scoring synthetic defects (most confident misses).** The last column is the share of the category's held-out normals that score at least as high:

| proxy index | type | score | area px | mean change | source normal | normals ≥ it |
|---|---|---|---|---|---|---|
| 191 | texture | 1.109 | 46 | 56 | 189 | 38% |
| 251 | texture | 1.166 | 44 | 38 | 249 | 21% |
| 116 | texture | 1.184 | 84 | 28 | 114 | 17% |
| 2 | spot | 1.235 | 65 | 56 | 0 | 13% |
| 167 | spot | 1.244 | 401 | 25 | 165 | 13% |
| 73 | cutpaste | 1.276 | 197 | 17 | 72 | 13% |
| 94 | texture | 1.277 | 52 | 43 | 93 | 13% |
| 175 | spot | 1.307 | 162 | 29 | 174 | 11% |

**Highest-scoring held-out normals (most confident false alarms).** The last column is the share of synthetic defects that score at or below them:

| proxy index | score | synthetic ≤ it |
|---|---|---|
| 15 | 1.887 | 27% |
| 267 | 1.843 | 24% |
| 42 | 1.553 | 9% |
| 183 | 1.503 | 8% |
| 234 | 1.471 | 7% |
| 135 | 1.445 | 7% |
| 255 | 1.445 | 7% |
| 117 | 1.414 | 7% |

### macaroni2

- **Proxy images:** 270: 90 held-out normals and 180 synthetic defects (two per held-out normal).
- **Image AUROC** (recomputed from the saved scores): 0.9453.
- **Score distributions** (saved image score = maximum patch nearest-neighbour distance):
  - normals: min 1.222, q25 1.369, median 1.457, q75 1.583, max 1.947 (CV 0.107);
  - synthetic: min 1.271, q25 1.948, median 2.392, q75 2.792, max 3.945.
- **Separation d′:** 2.23 (difference of means over the pooled standard deviation).
- **Overlap** (rank-based; no threshold is applied):
  - 135/180 synthetic defects score above every normal (rank-unambiguous detections);
  - 5/90 normals score below every synthetic defect;
  - 45 synthetic defects lie inside the normal score range;
  - 9 synthetic defects score below the normal median.
- **Synthetic-defect visibility:**
  - median area 134 px; median mean absolute change 78.0 grey levels (versus the source normal);
  - Spearman ρ of score with area 0.31, with mean change 0.72, and with change × √area 0.80.
- **Natural variation of the held-out normals:** image-variation index 18.2 (mean absolute deviation from the category's median normal image, grey levels).
- **Foreground fallback** (whole-image placement): 0 held-out images, 0 defects.

| Defect type | n | AUROC vs all normals | median score | median share of normals ≥ it | below normal median | at or below max normal | median area px | median change |
|---|---|---|---|---|---|---|---|---|
| cutpaste | 36 | 0.991 | 2.766 | 0.00 | 0 | 3 | 388 | 92 |
| missing | 36 | 0.986 | 2.710 | 0.00 | 0 | 5 | 110 | 165 |
| scratch | 36 | 0.984 | 2.215 | 0.00 | 0 | 10 | 32 | 87 |
| spot | 36 | 0.792 | 1.773 | 0.05 | 8 | 24 | 167 | 34 |
| texture | 36 | 0.974 | 2.435 | 0.00 | 1 | 3 | 162 | 72 |

**Lowest-scoring synthetic defects (most confident misses).** The last column is the share of the category's held-out normals that score at least as high:

| proxy index | type | score | area px | mean change | source normal | normals ≥ it |
|---|---|---|---|---|---|---|
| 211 | spot | 1.271 | 77 | 15 | 210 | 94% |
| 143 | spot | 1.311 | 85 | 16 | 141 | 89% |
| 212 | texture | 1.361 | 59 | 47 | 210 | 78% |
| 23 | spot | 1.382 | 302 | 23 | 21 | 68% |
| 91 | spot | 1.384 | 154 | 30 | 90 | 67% |
| 226 | spot | 1.395 | 139 | 31 | 225 | 61% |
| 121 | spot | 1.420 | 253 | 25 | 120 | 54% |
| 136 | spot | 1.441 | 342 | 43 | 135 | 52% |

**Highest-scoring held-out normals (most confident false alarms).** The last column is the share of synthetic defects that score at or below them:

| proxy index | score | synthetic ≤ it |
|---|---|---|
| 228 | 1.947 | 25% |
| 51 | 1.908 | 22% |
| 33 | 1.892 | 21% |
| 6 | 1.870 | 21% |
| 147 | 1.756 | 17% |
| 48 | 1.710 | 13% |
| 66 | 1.701 | 13% |
| 3 | 1.682 | 13% |

