# Demo website: Industrial Anomaly Detection (PatchCore ResNet18, VisA)

A small local website for the project:
- **Project page** (`/`): presents the final, saved results. It runs no model and opens no dataset image.
- **Try your own image** (`/try`): upload a photo, pick its product category, and the frozen model of that
  category scores it and shows an anomaly map. This is exploratory and not part of the official results.

## Launch

From the project folder, in an environment with the packages of `demo_app/requirements.txt`:

```powershell
python demo_app/app.py
```

Then open <http://127.0.0.1:5000> in a browser. Stop the server with `Ctrl+C`. Setup steps are in the
project's main `README.md`.

- **Website:** needs Flask.
- **Upload page:** on the first upload it starts a second process with PyTorch. By default that is the same
  Python as the website. If Flask and PyTorch are in different environments, set `MODEL_PYTHON` in `.env`
  (see `.env.example`) to the Python that has PyTorch.

## Using "Try your own image"

1. Choose the category that matches your image, for example `pcb1` for that circuit board.
2. Upload a JPG or PNG (up to 20 MB) and press **Analyse image**.
3. The page shows the image as the model sees it (resized to 256×256), the anomaly map (red = unusual), the score
   and the category's threshold. Scores above the threshold are "flagged".

**How it works:**
- **Loading:** the first analysis takes about 20 seconds while the model loads. After that, each image takes well
  under a second on the GPU. Changing category loads a different model.
- **What models expect:** each category's model has learned only normal photos of its own product. Use a photo of
  that product taken in a similar way to the VisA images; on other kinds of image the score has no meaning.
- **Faithfulness:** the page prepares the image and colours the map exactly as the evaluation pipeline did. It was
  checked on held-out normal training images, where its scores equal the saved pipeline scores exactly.
- **Nothing is kept:** uploads stay in memory and nothing is written to disk. The checkpoints are loaded read-only
  after their SHA-256 is checked against `protocol/stage4_frozen_checkpoints.sha256`.

## Where the project page's data comes from

| Section | Source file (read-only) |
|---|---|
| Results: image AUROC and AUPRO, 12 and 10 categories, 95% intervals | `results_final_analysis/stage5_results.json` |
| Category results table | `results_final_analysis/final_results.csv` |
| Image demonstration | `results_final/figures/<category>.png`: the saved stage-4 figures (4 anomalous and 1 normal test image per category, each shown as original image, ground truth and saved anomaly map) |
| Proxy-validation numbers in Limitations | `results_validation/selection.json`, `results_validation/audit_stage3/scripts/audit_results.json` |

## Files

- `app.py`: the Flask website.
- `infer_worker.py`: the model process for the upload page.
- `templates/index.html`, `templates/try.html`: the two pages.
- `static/style.css`: the styling.

The server listens on `127.0.0.1` only, so it is not reachable from other computers.
