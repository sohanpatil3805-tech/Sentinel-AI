# Sentinel-AI

This project implements and evaluates PatchCore with a frozen ResNet18 backbone for industrial
anomaly detection on all 12 categories of the VisA dataset.

This repository contains the demonstration: a small website that presents the results and lets you
score your own images with the trained models.

- **Project page** (`/`): official test results for the 12 VisA categories, with 95% bootstrap
  confidence intervals, example detections and the method's limitations.
  Mean image AUROC is 0.918 [0.906, 0.929] and mean AUPRO is 0.881 [0.870, 0.893].
- **Try your own image** (`/try`): upload a photo, pick the matching category and get an anomaly
  score, a normal or anomalous verdict, and a heatmap showing where the model sees a defect.

The models are the frozen checkpoints from the project's final evaluation. Nothing is trained, and
uploaded images stay in memory: they are never saved.

## What you need

- Python 3.13 (3.11 or newer should also work)
- About 1.3 GB of disk for the checkpoints, plus the Python packages (about 1 GB for the CPU version
  of PyTorch, about 4.5 GB for the CUDA version)
- No GPU is required. Scoring one image took about 0.25 s on a laptop CPU and 0.03 s on an NVIDIA GPU.
  CPU and GPU scores can differ in the fourth decimal place; the verdicts are the same.

## Setup

**1. Get the code**

```powershell
git clone https://github.com/sohanpatil3805-tech/Sentinel-AI.git
cd Sentinel-AI
```

**2. Create an environment and install the packages**

Windows (PowerShell):

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Linux or macOS:

```bash
python3.13 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

*Optional, for an NVIDIA GPU:* run this before the `requirements.txt` line:

```
python -m pip install torch==2.11.0 torchvision==0.26.0 --index-url https://download.pytorch.org/whl/cu128
```

**3. Download the model checkpoints**

The 12 checkpoint files (1.23 GB in total) are too large for GitHub, so they are shared on Google Drive:

> **Checkpoints:** <GOOGLE_DRIVE_LINK>

Put all 12 `.pt` files directly in the `checkpoints/` folder, for example `checkpoints/pcb1.pt`.

**4. Check the downloads (recommended)**

```powershell
Get-Content checkpoints.sha256 | ForEach-Object {
  $hash, $file = $_ -split '\s+', 2
  $ok = (Get-FileHash $file -Algorithm SHA256).Hash.ToLower() -eq $hash
  "{0}  {1}" -f ($(if ($ok) {'OK  '} else {'FAIL'}), $file)
}
```

On Linux, macOS or Git Bash, run `sha256sum -c checkpoints.sha256` instead. Every line should say OK.
The demo also checks each file's hash before loading it and refuses a file that doesn't match.

## Run

```powershell
python app.py
```

Then open <http://127.0.0.1:5000>. Stop the server with Ctrl+C.

The first image you score takes 20–60 seconds. In that time the model process starts, torchvision
downloads the ImageNet ResNet18 backbone (47 MB, once per computer) and the category's checkpoint is
loaded. After that, each image takes about a second or less. Switching to another category loads its
checkpoint, which takes a few seconds.

## Using "Try your own image"

1. Choose the category that matches the object in your photo, for example `pcb1` for that circuit board.
   Each model only knows its own object; a photo of something else will usually be flagged.
2. Upload a JPG or PNG (up to 20 MB). It is resized to 256×256, as in training.
3. Read the result:
   - **Score** compared with the category's **threshold**. Above the threshold the image is flagged as
     anomalous. The threshold is the 99th percentile of the scores of normal images held out in training.
   - **Heatmap**: blue means as normal as the typical held-out normal image; red means at or above the
     category's pixel threshold, where the model considers a region anomalous.

The results on your own images are for exploration only. Photos taken differently from VisA (other
lighting, angle, background or zoom) are often flagged even when the object has no defect.

## Settings (optional)

Defaults work without any configuration. To change them, copy `.env.example` to `.env` and fill in
only what you need:

| Setting | Default | Meaning |
|---|---|---|
| `DEMO_HOST` | `127.0.0.1` | Address of the website. Use `0.0.0.0` only on a network you trust. |
| `DEMO_PORT` | `5000` | Port of the website |
| `MODEL_PYTHON` | the Python running `app.py` | A different Python with PyTorch, if Flask and PyTorch are in separate environments |
| `CHECKPOINT_DIR` | `checkpoints` | Folder with the 12 `.pt` files |
| `DATA_DIR` | `data` | Folder with the saved results, thresholds and figures |

There are no passwords or API keys. Don't commit your `.env`; `.gitignore` already excludes it.

## What's in the repository

```
app.py                 the website (Flask)
infer_worker.py        model process used by /try (PyTorch)
templates/, static/    page templates and style sheet
src/                   the project's model code (PatchCore, ResNet18 features, image loading)
data/results/          saved official test metrics and validation summary
data/thresholds/       each category's metrics.json, which holds its decision thresholds
data/figures/          saved example detections from the official test set
checkpoints/           put the downloaded .pt files here (not in Git)
checkpoints.sha256     SHA-256 of the 12 checkpoints
CHECKPOINTS_MANIFEST.md  checkpoint names, sizes and hashes
```

The VisA dataset itself is **not** needed to run the demo, and is not included.

## Troubleshooting

- **"checkpoint … was not found"**: the `.pt` file isn't in `checkpoints/`, or `CHECKPOINT_DIR` points elsewhere.
- **"does not match its SHA-256"**: the download is incomplete or a different file. Download it again.
- **"the model process did not start"**: PyTorch isn't installed in the Python that runs the model. Check
  `python -c "import torch; print(torch.__version__)"`, or set `MODEL_PYTHON`.
- **The first upload seems stuck**: wait up to a minute; it is downloading the backbone weights. A
  computer without internet access needs `resnet18-f37072fd.pth` copied into the torch hub cache
  (`~/.cache/torch/hub/checkpoints/`).
- **Port 5000 is in use**: set `DEMO_PORT=5050` in `.env`.

## Credits

- Dataset: VisA, *SPot-the-Difference Self-Supervised Pre-training for Anomaly Detection and
  Segmentation* (Zou et al., ECCV 2022), released under CC BY 4.0. The example figures in
  `data/figures/` contain VisA images.
- Method: PatchCore, *Towards Total Recall in Industrial Anomaly Detection* (Roth et al., CVPR 2022),
  reimplemented in this project with an ImageNet ResNet18 backbone.
