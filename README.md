# Sentinel-AI

This project implements and evaluates PatchCore with a frozen ResNet18 backbone for industrial
anomaly detection on all 12 categories of the VisA dataset.

On the official VisA test split, over the 12 categories, with 95% bootstrap confidence intervals:

| Metric | Mean over 12 categories | Mean over the 10 categories never seen before testing |
|---|---|---|
| Image AUROC | 0.918 [0.906, 0.929] | 0.908 [0.895, 0.922] |
| AUPRO (pixel level) | 0.881 [0.870, 0.893] | 0.877 [0.864, 0.889] |

The full write-up is [reports/FINAL_REPORT.md](reports/FINAL_REPORT.md).

The repository includes a **demo website** that presents these results and lets you score your own
images with the 12 trained models.

## Run the demo

### What you need

- **Git and Git LFS.** The 12 model checkpoints (1.17 GB) are stored with Git LFS. Install it from
  <https://git-lfs.com> (Git for Windows usually includes it), then run `git lfs install` once.
- **Python 3.13** (3.11 or newer should also work).
- **Disk:** about 1.3 GB for the repository, plus the Python packages: about 1 GB with the CPU build of
  PyTorch, or about 4.5 GB with the CUDA build.
- **GPU:** not required. One image takes about 0.25 s on a laptop CPU and 0.03 s on an NVIDIA GPU.

### 1. Clone

```powershell
git lfs install
git clone https://github.com/sohanpatil3805-tech/Sentinel-AI.git
cd Sentinel-AI
```

The clone downloads the checkpoints, so it takes a while. **Please clone once and keep your copy.**
The free GitHub plan allows about 8 full checkpoint downloads per month for the whole team.

If you cloned before installing Git LFS, the `.pt` files are small placeholders. Install Git LFS,
then run `git lfs pull` in the folder.

### 2. Install the packages

Windows (PowerShell):

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r demo_app/requirements.txt
```

Linux or macOS:

```bash
python3.13 -m venv .venv
source .venv/bin/activate
python -m pip install -r demo_app/requirements.txt
```

*Optional, for an NVIDIA GPU:* run this before the requirements line:

```
python -m pip install torch==2.11.0 torchvision==0.26.0 --index-url https://download.pytorch.org/whl/cu128
```

### 3. Start the website

```powershell
python demo_app/app.py
```

Then open <http://127.0.0.1:5000>. Stop the server with Ctrl+C.

- **Project page** (`/`): results per category, example detections from the test set, and the method's
  limitations.
- **Try your own image** (`/try`): choose a category, upload a JPG or PNG, and get an anomaly score, a
  normal or anomalous verdict, and a heatmap of where the model sees a defect.

The first image you score takes 20–60 seconds. In that time the model process starts, torchvision
downloads the ImageNet ResNet18 backbone (47 MB, once per computer) and the checkpoint loads. After
that, each image takes about a second or less.

**Choosing images:** each model knows only normal photos of its own product. Use the matching category,
for example `pcb1` for that circuit board. Photos taken differently from VisA (other lighting, angle,
background or zoom) are often flagged even when the object has no defect. Results on your own images are
exploratory and not part of the evaluation. Uploaded images stay in memory and are never saved.

**Settings (optional):** copy `.env.example` to `.env` to change the port (`DEMO_PORT`) or the host, or to
use a separate Python for the model (`MODEL_PYTHON`). There are no passwords or keys; don't commit `.env`.

### Troubleshooting

| Message or problem | Fix |
|---|---|
| "…is only a Git LFS placeholder" | Install Git LFS, then run `git lfs pull` |
| "…does not match its frozen hash" | The file is incomplete or changed: run `git lfs pull`, or `git checkout -- checkpoints` |
| "the model process did not start" | PyTorch is missing. Check with `python -c "import torch"`, or set `MODEL_PYTHON` in `.env` |
| The first upload seems stuck | Wait up to a minute while the backbone downloads (internet needed once) |
| Port 5000 is already in use | Put `DEMO_PORT=5050` in `.env` |

## What's in the repository

| Folder or file | Contents |
|---|---|
| `demo_app/` | The demo website (Flask) and its model process |
| `src/` | The project's code: data loading, PatchCore, PaDiM and CAE methods, metrics, evaluation |
| `run.py`, `run_validation.py` | Research pipeline entry points (need the VisA dataset) |
| `tests/` | Unit tests |
| `checkpoints/validation/patchcore_r18/p3_r0.1/` | The 12 frozen PatchCore ResNet18 checkpoints (Git LFS) |
| `protocol/` | Frozen evaluation protocol, its amendments, and the checkpoint hash list |
| `results_validation/` | Stage 3: proxy validation used to select the model |
| `results_final/` | Stage 4: official test predictions, metrics and figures (anomaly maps not included) |
| `results_final_analysis/` | Stage 5: bootstrap confidence intervals and final tables |
| `reports/` | Final report, decisions, deviations and audits |

**Not included:** the VisA dataset, earlier experiments (`results/`), the stage-4 anomaly maps (540 MB)
and working files. The demo doesn't need any of them.

Files are stored byte-for-byte, so the SHA-256 lists still verify after cloning, for example
`protocol/stage4_frozen_checkpoints.sha256`. The 12 `maps_default.npy` lines in
`results_final/manifest.sha256` will report missing files, because the maps aren't included.

## Rerunning the research (optional)

This needs the VisA dataset, downloaded from its official source into `VisA/`, and the full research
environment (`requirements.txt`, CUDA build of PyTorch). The unit tests run without the dataset if the
tests that read it are skipped:

```powershell
python -m pip install -r requirements.txt --extra-index-url https://download.pytorch.org/whl/cu128
python -m pytest -k "not official_split_counts and not paths_masks and not annotations_cover and not real_masks"
```

## Credits

- **Dataset:** VisA, *SPot-the-Difference Self-Supervised Pre-training for Anomaly Detection and
  Segmentation* (Zou et al., ECCV 2022), released under CC BY 4.0. The figures in `results_final/figures/`
  contain VisA images.
- **Method:** PatchCore, *Towards Total Recall in Industrial Anomaly Detection* (Roth et al., CVPR 2022),
  reimplemented here with an ImageNet ResNet18 backbone.
