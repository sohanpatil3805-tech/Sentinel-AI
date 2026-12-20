"""Model process for the demo's "Try your own image" page.

Runs in a Python environment that has PyTorch (MODEL_PYTHON; by default the website's own Python).
The website starts it and talks to it over stdin/stdout, one JSON object per line:

    request : {"category": "pcb1", "image_b64": "<base64 image file>"}
    response: {"ok": true, "score": ..., "threshold": ..., "flagged": ..., "input_png": ..., "overlay_png": ...}

It loads the frozen stage-3 checkpoint of the chosen category read-only, after checking its SHA-256
against protocol/stage4_frozen_checkpoints.sha256, and scores the uploaded image exactly as the
pipeline does (256x256 Pillow bilinear resize, PatchCore ResNet18). Nothing is written to disk.
The results are exploratory and are not part of the official evaluation.
"""
import base64
import hashlib
import io
import json
import os
import sys
import time
from pathlib import Path

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
PROJECT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT))

import numpy as np  # noqa: E402
import torch  # noqa: E402
from matplotlib import colormaps  # noqa: E402
from PIL import Image, UnidentifiedImageError  # noqa: E402

from src import config  # noqa: E402
from src.data import load_image  # noqa: E402
from src.methods import build_method  # noqa: E402

CHECKPOINTS = PROJECT / "checkpoints" / "validation" / "patchcore_r18" / "p3_r0.1"
FROZEN = {Path(line.split()[1].lstrip("*")).stem: line.split()[0]
          for line in (PROJECT / "protocol" / "stage4_frozen_checkpoints.sha256").read_text().splitlines() if line.strip()}
DEVICE = torch.device("cuda" if torch.cuda.is_available() else "cpu")
_loaded = {"category": None, "model": None, "thresholds": None}


def sha256(path):
    with open(path, "rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def get_model(category):
    """Load one category's frozen model (only one is kept in memory at a time)."""
    if _loaded["category"] == category:
        return _loaded["model"], _loaded["thresholds"]
    path = CHECKPOINTS / f"{category}.pt"
    if not path.is_file():
        raise RuntimeError(f"checkpoint {path.name} was not found in {CHECKPOINTS}")
    if path.stat().st_size < 1024 * 1024:
        raise RuntimeError(f"checkpoint {path.name} is only a Git LFS placeholder: install Git LFS, "
                           "then run 'git lfs pull' in the project folder")
    if sha256(path) != FROZEN[category]:
        raise RuntimeError(f"checkpoint {path.name} does not match its frozen hash")
    payload = torch.load(path, map_location="cpu", weights_only=True)
    cfg = config.method_config("patchcore_r18")
    if payload["config"] != cfg:
        raise RuntimeError("checkpoint settings differ from the frozen configuration")
    _loaded["model"] = None
    if DEVICE.type == "cuda":
        torch.cuda.empty_cache()
    model = build_method(cfg, DEVICE, config.SEED, config.IMAGE_SIZE, config.BLUR_SIGMA)
    model.load_state(payload["state"])
    del payload
    metrics = json.loads((PROJECT / "results_final" / "patchcore_r18" / category / "metrics.json").read_text(encoding="utf-8"))
    _loaded.update(category=category, model=model, thresholds=metrics["thresholds"]["default"])
    return model, _loaded["thresholds"]


def png_b64(rgb_uint8):
    buf = io.BytesIO()
    Image.fromarray(rgb_uint8).save(buf, format="PNG")
    return base64.b64encode(buf.getvalue()).decode("ascii")


def score(category, image_bytes):
    model, thr = get_model(category)
    image = load_image(io.BytesIO(image_bytes), config.IMAGE_SIZE)          # [3, 256, 256] uint8, as in the pipeline
    t0 = time.perf_counter()
    with torch.inference_mode():
        out = model.predict_batch(torch.from_numpy(image[None]).to(DEVICE))["default"]
    s = float(out[0][0].cpu())
    amap = out[1][0].float().cpu().numpy()
    ms = (time.perf_counter() - t0) * 1000
    # Same colour scale as the saved stage-4 figures: held-out normal median -> pixel threshold.
    lo, hi = thr["val_map_median"], thr["pixel"]
    heat = colormaps["jet"](np.clip((amap - lo) / max(hi - lo, 1e-12), 0, 1))[..., :3]
    rgb = image.transpose(1, 2, 0).astype(np.float32) / 255
    overlay = (0.5 * rgb + 0.5 * heat) * 255
    return {"ok": True, "category": category, "score": s, "threshold": thr["image"], "flagged": s > thr["image"],
            "map_max": float(amap.max()), "pixel_threshold": hi, "ms": round(ms, 1), "device": DEVICE.type,
            "input_png": png_b64(image.transpose(1, 2, 0)), "overlay_png": png_b64(overlay.round().astype(np.uint8))}


def main():
    print(json.dumps({"ready": True, "device": DEVICE.type}), flush=True)
    for line in sys.stdin:
        try:
            req = json.loads(line)
            if req["category"] not in FROZEN:
                raise ValueError("unknown category")
            reply = score(req["category"], base64.b64decode(req["image_b64"]))
        except UnidentifiedImageError:
            reply = {"ok": False, "error": "That file is not an image the model can read (try JPG or PNG)."}
        except Exception as exc:  # report the problem to the page instead of crashing
            reply = {"ok": False, "error": f"{type(exc).__name__}: {exc}"}
        print(json.dumps(reply), flush=True)


if __name__ == "__main__":
    main()
