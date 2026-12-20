# VisA results (official 1cls split)

Thresholds for F1, recall and FPR come from held-out training normals (99th percentile), never from test images. `[l2 map]` rows are a secondary CAE readout, not its main result. RAM and commit peaks are for the GPU process of each job; on Windows the commit includes about 1.2 GB for loading torch and CUDA plus all GPU memory the process reserves.

| Category | Method | Img AUROC | Img AP | Img F1 | Img recall | Img FPR | Pix AUROC | Pix AP | AUPRO@0.3 | Pix F1 | Fit s | ms/img | GPU reserved peak MB | RAM peak MB | Commit peak MB | Model MB |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| candle | patchcore_r18 | 0.964 | 0.967 | 0.790 | 0.660 | 0.010 | 0.989 | 0.212 | 0.949 | 0.276 | 147 | 26.3 | 380 | 1506 | 2414 | 121.5 |
| capsules | patchcore_r18 | 0.721 | 0.854 | 0.597 | 0.430 | 0.017 | 0.974 | 0.566 | 0.700 | 0.578 | 55 | 15.8 | 312 | 1416 | 2326 | 73.2 |
| cashew | patchcore_r18 | 0.953 | 0.977 | 0.765 | 0.620 | 0.000 | 0.989 | 0.585 | 0.930 | 0.595 | 38 | 12.7 | 300 | 1393 | 2296 | 60.8 |
| chewinggum | patchcore_r18 | 0.993 | 0.997 | 0.964 | 0.930 | 0.000 | 0.988 | 0.597 | 0.844 | 0.269 | 39 | 13.0 | 300 | 1392 | 2295 | 61.2 |
| fryum | patchcore_r18 | 0.922 | 0.964 | 0.758 | 0.610 | 0.000 | 0.964 | 0.464 | 0.850 | 0.457 | 38 | 13.0 | 300 | 1392 | 2294 | 60.8 |
| macaroni1 | patchcore_r18 | 0.934 | 0.933 | 0.291 | 0.170 | 0.000 | 0.990 | 0.088 | 0.942 | 0.149 | 148 | 26.9 | 380 | 1506 | 2349 | 121.5 |
| macaroni2 | patchcore_r18 | 0.742 | 0.740 | 0.325 | 0.200 | 0.030 | 0.972 | 0.034 | 0.869 | 0.089 | 159 | 26.8 | 380 | 1506 | 2415 | 121.5 |
| pcb1 | patchcore_r18 | 0.937 | 0.926 | 0.553 | 0.390 | 0.020 | 0.997 | 0.854 | 0.916 | 0.795 | 149 | 27.3 | 376 | 1506 | 2398 | 122.1 |
| pcb2 | patchcore_r18 | 0.926 | 0.918 | 0.786 | 0.660 | 0.020 | 0.986 | 0.106 | 0.886 | 0.170 | 196 | 26.8 | 380 | 1506 | 2416 | 121.7 |
| pcb3 | patchcore_r18 | 0.941 | 0.942 | 0.788 | 0.670 | 0.030 | 0.988 | 0.191 | 0.866 | 0.199 | 150 | 26.8 | 376 | 1507 | 2399 | 122.2 |
| pcb4 | patchcore_r18 | 0.990 | 0.990 | 0.944 | 0.920 | 0.030 | 0.985 | 0.415 | 0.882 | 0.430 | 150 | 26.9 | 376 | 1508 | 2400 | 122.1 |
| pipe_fryum | patchcore_r18 | 0.995 | 0.997 | 0.980 | 0.970 | 0.020 | 0.992 | 0.586 | 0.942 | 0.523 | 40 | 12.8 | 300 | 1391 | 2295 | 60.8 |

## Mean over categories with every method finished

| Category | Method | Img AUROC | Img AP | Img F1 | Img recall | Img FPR | Pix AUROC | Pix AP | AUPRO@0.3 | Pix F1 | Fit s | ms/img | GPU reserved peak MB | RAM peak MB | Commit peak MB | Model MB |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| mean of 12 | patchcore_r18 | 0.918 | 0.934 | 0.712 | 0.603 | 0.015 | 0.985 | 0.391 | 0.881 | 0.378 | 109 | 21.3 | 347 | 1461 | 2358 | 97.4 |
