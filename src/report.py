"""Collect finished jobs into results/summary.csv and results/summary.md."""
from __future__ import annotations

import csv
import json
from collections import Counter
from pathlib import Path

METHOD_ORDER = ["padim", "patchcore_r18", "patchcore_wrn50", "cae"]
COLUMNS = [
    ("img_auroc", "Img AUROC"), ("img_ap", "Img AP"), ("img_f1", "Img F1"),
    ("img_recall", "Img recall"), ("img_fpr", "Img FPR"),
    ("pix_auroc", "Pix AUROC"), ("pix_ap", "Pix AP"), ("aupro", "AUPRO@0.3"), ("pix_f1", "Pix F1"),
    ("fit_s", "Fit s"), ("latency_ms", "ms/img"), ("gpu_peak_mb", "GPU reserved peak MB"),
    ("ram_peak_mb", "RAM peak MB"), ("commit_peak_mb", "Commit peak MB"), ("model_mb", "Model MB"),
]


def collect(results_dir: Path) -> list[dict]:
    rows = []
    for f in sorted(Path(results_dir).glob("*/*/metrics.json")):
        r = json.loads(f.read_text(encoding="utf-8"))
        res, fit = r["resources"], r["fit"]
        gpu_peak = max(fit.get("gpu_peak_reserved_mb", 0), res["val"]["gpu_peak_reserved_mb"],
                       res["test"]["gpu_peak_reserved_mb"])
        for variant, m in r["results"].items():
            primary = variant == r["primary_variant"]
            rows.append({
                "category": r["category"], "method": r["method"] if primary else f"{r['method']} [{variant} map]",
                "base_method": r["method"], "primary": primary,
                "img_auroc": m["image"]["auroc"], "img_ap": m["image"]["ap"], "img_f1": m["image"]["f1"],
                "img_recall": m["image"]["recall"], "img_fpr": m["image"]["fpr"],
                "pix_auroc": m["pixel"]["auroc"], "pix_ap": m["pixel"]["ap"], "aupro": m["pixel"]["aupro"],
                "pix_f1": m["pixel"]["f1"],
                "fit_s": fit.get("seconds", float("nan")), "latency_ms": res["test"]["latency_ms_median"],
                "gpu_peak_mb": gpu_peak, "ram_peak_mb": res["process_peak_ram_mb"],
                "commit_peak_mb": res.get("process_peak_commit_mb", res.get("process_peak_private_mb", float("nan"))),
                "model_mb": res["model_mb"],
                "_config": json.dumps(r["config"], sort_keys=True),
            })

    def key(row):
        base = row["base_method"]
        return (row["category"], METHOD_ORDER.index(base) if base in METHOD_ORDER else 99, not row["primary"])

    return sorted(rows, key=key)


def _fmt(key: str, v) -> str:
    if key in ("fit_s", "gpu_peak_mb", "ram_peak_mb", "commit_peak_mb"):
        return f"{v:.0f}"
    if key in ("latency_ms", "model_mb"):
        return f"{v:.1f}"
    return f"{v:.3f}"


def write_summary(results_dir: Path) -> list[dict]:
    results_dir = Path(results_dir)
    rows = collect(results_dir)
    if not rows:
        return rows
    # Rows whose method settings differ from that method's most common settings are
    # marked, listed, and left out of the means, so no mean mixes settings silently.
    usual = {b: Counter(r["_config"] for r in rows if r["base_method"] == b).most_common(1)[0][0]
             for b in {r["base_method"] for r in rows}}
    for r in rows:
        r["same_settings"] = r["_config"] == usual[r["base_method"]]
    with open(results_dir / "summary.csv", "w", newline="", encoding="utf-8") as f:
        fields = [k for k in rows[0] if k != "_config"]
        w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)

    lines = ["# VisA results (official 1cls split)", "",
             "Thresholds for F1, recall and FPR come from held-out training normals (99th percentile), "
             "never from test images. `[l2 map]` rows are a secondary CAE readout, not its main result. "
             "RAM and commit peaks are for the GPU process of each job; on Windows the commit includes "
             "about 1.2 GB for loading torch and CUDA plus all GPU memory the process reserves.", ""]
    header = "| Category | Method | " + " | ".join(label for _, label in COLUMNS) + " |"
    sep = "|" + "---|" * (len(COLUMNS) + 2)
    lines += [header, sep]
    for row in rows:
        mark = "" if row["same_settings"] else " (other settings)"
        lines.append(f"| {row['category']} | {row['method']}{mark} | "
                     + " | ".join(_fmt(k, row[k]) for k, _ in COLUMNS) + " |")
    categories = sorted({r["category"] for r in rows})
    if len(categories) > 1:
        lines += ["", f"## Mean over categories with every method finished", "", header, sep]
        methods = list(dict.fromkeys(r["method"] for r in rows))
        complete = [c for c in categories if {r["method"] for r in rows if r["category"] == c} >= set(methods)]
        for m in methods:
            sub = [r for r in rows if r["method"] == m and r["category"] in complete and r["same_settings"]]
            if sub:
                lines.append(f"| mean of {len(sub)} | {m} | "
                             + " | ".join(_fmt(k, sum(r[k] for r in sub) / len(sub)) for k, _ in COLUMNS) + " |")
    odd = [r for r in rows if not r["same_settings"] and r["primary"]]
    if odd:
        lines += ["", "## Jobs run with other settings (not included in the means)", ""]
        for r in odd:
            mine, base = json.loads(r["_config"]), json.loads(usual[r["base_method"]])
            diff = ", ".join(f"{k}: {base.get(k)} -> {mine.get(k)}" for k in sorted(set(mine) | set(base))
                             if mine.get(k) != base.get(k))
            lines.append(f"- {r['category']} / {r['base_method']}: {diff}")
    failed = [json.loads(f.read_text(encoding="utf-8")) for f in sorted(results_dir.glob("*/*/error.json"))
              if not (f.parent / "metrics.json").exists()]
    if failed:
        lines += ["", "## Failed jobs", "", "| Category | Method | Kind | Phase | Error |", "|---|---|---|---|---|"]
        for e in failed:
            msg = e["message"].replace("|", "/").replace("\n", " ")[:160]
            lines.append(f"| {e['category']} | {e['method']} | {e['kind']} | {e['phase']} | {e['exception']}: {msg} |")
    (results_dir / "summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return rows
