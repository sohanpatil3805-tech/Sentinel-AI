"""Read-only demonstration website for the Industrial Anomaly Detection project.

It only reads saved results:
- results_final_analysis/stage5_results.json and final_results.csv (official test metrics),
- results_final/figures/<category>.png (saved stage-4 example figures),
- results_validation/ (stage-3 proxy-validation summary, for the limitations section).

The project page runs no model and opens no dataset image. The separate "Try your own image" page
(/try) scores uploaded images with the frozen models through infer_worker.py; uploads stay in
memory and nothing is written.
Start: python demo_app/app.py, then open http://127.0.0.1:5000
Optional settings come from the environment or from a .env file in the project folder (see .env.example).
"""
import atexit
import base64
import csv
import json
import os
import queue
import subprocess
import sys
import threading
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent


def load_env_file(path):
    """Read KEY=VALUE lines from .env; values already set in the environment win."""
    if not path.is_file():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            key, value = line.split("=", 1)
            value = value.strip().strip('"').strip("'")
            if value:
                os.environ.setdefault(key.strip(), value)


load_env_file(PROJECT / ".env")

from flask import Flask, abort, render_template, request, send_from_directory  # noqa: E402

FIGURES = PROJECT / "results_final" / "figures"
CATEGORIES = ["candle", "capsules", "cashew", "chewinggum", "fryum", "macaroni1",
              "macaroni2", "pcb1", "pcb2", "pcb3", "pcb4", "pipe_fryum"]


def read_json(relative):
    with open(PROJECT / relative, encoding="utf-8") as f:
        return json.load(f)


def load_results():
    """Collect every number shown on the page from the saved files."""
    stage5 = read_json("results_final_analysis/stage5_results.json")
    with open(PROJECT / "results_final_analysis/final_results.csv", encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    selection = read_json("results_validation/selection.json")
    audit = read_json("results_validation/audit_stage3/scripts/audit_results.json")

    def metric(summary, key):
        return {"value": summary[key]["value"], "low": summary[key]["ci"][0], "high": summary[key]["ci"][1]}

    categories = []
    for r in rows:
        categories.append({
            "name": r["category"],
            "exposed": r["test_exposed_in_trial"] == "True",
            "n_test": int(r["n_test"]),
            "n_anomalous": int(r["n_anomalous"]),
            "img_auroc": float(r["img_auroc"]),
            "img_auroc_low": float(r["img_auroc_ci_lo"]),
            "img_auroc_high": float(r["img_auroc_ci_hi"]),
            "img_ap": float(r["img_ap"]),
            "pix_auroc": float(r["pix_auroc"]),
            "pix_ap": float(r["pix_ap"]),
            "aupro": float(r["aupro"]),
            "aupro_low": float(r["aupro_ci_lo"]),
            "aupro_high": float(r["aupro_ci_hi"]),
            "latency_ms": float(r["latency_ms_median"]),
        })
    proxy = selection["families"]["patchcore_r18"]["candidates"][0]
    return {
        "all12": {"img_auroc": metric(stage5["mean_12"], "img_auroc"), "aupro": metric(stage5["mean_12"], "aupro")},
        "untouched10": {"img_auroc": metric(stage5["mean_10_untouched"], "img_auroc"),
                        "aupro": metric(stage5["mean_10_untouched"], "aupro")},
        "robust": all(v["agree"] for v in stage5["robustness"].values()),
        "rank_agreement": stage5["proxy_vs_test_rank_agreement"]["img_auroc_12"]["spearman"],
        "categories": categories,
        "n_test_total": sum(c["n_test"] for c in categories),
        "proxy": {"mean_s": proxy["mean_S"], "s_low": proxy["S_ci"][0], "s_high": proxy["S_ci"][1],
                  "img_auroc": audit["averages"]["mean"]["img_auroc"], "aupro": audit["averages"]["mean"]["aupro"]},
    }


app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 20 * 1024 * 1024  # uploads up to 20 MB
RESULTS = load_results()

# ---------------------------------------------------------------- "Try your own image"
# The model runs in a separate process (infer_worker.py), started on the first upload. By default it
# uses the same Python as the website; set MODEL_PYTHON to use another environment that has PyTorch.
# Uploads stay in memory; nothing is saved.
MODEL_PYTHON = os.environ.get("MODEL_PYTHON") or sys.executable
WORKER = Path(__file__).resolve().parent / "infer_worker.py"


class ModelProcess:
    def __init__(self):
        self.proc, self.lines, self.lock = None, None, threading.Lock()

    def _start(self):
        env = dict(os.environ, OPENBLAS_NUM_THREADS="1", PYTHONDONTWRITEBYTECODE="1")
        self.proc = subprocess.Popen([str(MODEL_PYTHON), "-u", str(WORKER)], cwd=PROJECT, env=env, text=True,
                                     stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        self.lines = queue.Queue()
        threading.Thread(target=lambda p=self.proc, q=self.lines: [q.put(l) for l in p.stdout] + [q.put("")],
                         daemon=True).start()
        if not json.loads(self.lines.get(timeout=300) or '{"ready": false}').get("ready"):
            self.proc = None
            raise RuntimeError("the model process did not start (is PyTorch installed in MODEL_PYTHON?)")

    def ask(self, category, image_bytes):
        with self.lock:  # one image at a time
            if self.proc is None or self.proc.poll() is not None:
                self._start()
            self.proc.stdin.write(json.dumps({"category": category,
                                              "image_b64": base64.b64encode(image_bytes).decode("ascii")}) + "\n")
            self.proc.stdin.flush()
            reply = self.lines.get(timeout=300)
            if not reply:
                self.proc = None
                raise RuntimeError("the model process stopped unexpectedly")
            return json.loads(reply)

    def stop(self):
        if self.proc is not None and self.proc.poll() is None:
            self.proc.stdin.close()
            try:
                self.proc.wait(timeout=10)
            except subprocess.TimeoutExpired:
                self.proc.kill()


MODEL = ModelProcess()
atexit.register(MODEL.stop)


@app.route("/try", methods=["GET", "POST"])
def try_image():
    category = request.values.get("category", "pcb1")
    if category not in CATEGORIES:
        category = "pcb1"
    result, error = None, None
    if request.method == "POST":
        upload = request.files.get("image")
        data = upload.read() if upload else b""
        if not data:
            error = "Please choose an image file."
        else:
            try:
                result = MODEL.ask(category, data)
                if not result.get("ok"):
                    error, result = result.get("error", "The image could not be scored."), None
            except Exception as exc:
                error = f"The model could not run: {exc}"
    row = next(c for c in RESULTS["categories"] if c["name"] == category)
    return render_template("try.html", categories=CATEGORIES, category=category, row=row, result=result, error=error)


@app.errorhandler(413)
def too_large(_):
    return render_template("try.html", categories=CATEGORIES, category="pcb1",
                           row=next(c for c in RESULTS["categories"] if c["name"] == "pcb1"),
                           result=None, error="That file is larger than 20 MB."), 413


@app.route("/")
def index():
    category = request.args.get("category", "pcb1")
    if category not in CATEGORIES:
        category = "pcb1"
    row = next(c for c in RESULTS["categories"] if c["name"] == category)
    return render_template("index.html", r=RESULTS, categories=CATEGORIES, category=category, row=row)


@app.route("/figure/<name>.png")
def figure(name):
    # Only the 12 saved stage-4 figures can be served.
    if name not in CATEGORIES:
        abort(404)
    return send_from_directory(FIGURES, f"{name}.png")


if __name__ == "__main__":
    app.run(host=os.environ.get("DEMO_HOST") or "127.0.0.1", port=int(os.environ.get("DEMO_PORT") or 5000),
            debug=False)
