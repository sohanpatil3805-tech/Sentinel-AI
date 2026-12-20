"""Stage-3 preflight: checks only. No model is fitted and no test data is read. Torch-free.

Writes results_validation/preflight.json and, generated from it,
results_validation/preflight_report.md. Measured values are reported separately from
estimates; the estimates are derived from the trial's measured timings and memory.
Exits non-zero unless every check passed (a check that could not run is a failure).
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import time
from collections import Counter
from pathlib import Path

from . import config
from .data import read_split, split_train_val, training_cache_dir, cache_path
from .monitor import MB, atomic_write_json, system_memory
from .synthetic import GENERATOR_VERSION, proxy_path
from .validation import (VALIDATION_DIR, baseline_candidate, job_config, load_protocol, validation_jobs)

ROOT = config.PROJECT_ROOT
MANIFEST = ROOT / "session_2026-12-20" / "review_resumed" / "manifest_before.sha256"
ARCHIVE_MANIFEST = ROOT / "session_2026-12-20" / "review_resumed" / "manifest_archived_checkpoints.sha256"
STAGE3_SOURCES = ["src/validation.py", "src/selection.py", "src/synthetic.py", "run_validation.py", "src/preflight.py"]
# Trial measurements (results/*/*/metrics.json) used for the estimates: seconds for
# fit_small (405 fit images) and fit_large (815), latency in ms per image at batch 1,
# and process peak commit in MB.
TRIAL = {"padim": {"fit": (2, 4), "latency": (3.3, 3.2), "commit": (2843, 2927)},
         "patchcore_r18": {"fit": (38, 146), "coreset": (36.1, 143.9), "latency": (12.4, 23.7), "commit": (2735, 3005)},
         "patchcore_wrn50": {"fit": (42, 156), "coreset": (36.4, 143.9), "latency": (39.7, 82.4), "commit": (3883, 4393)},
         "cae": {"fit": (541, 544), "latency": (5.2, 5.2), "commit": (2532, 2631)}}
STEP_OVERHEAD_S = 20  # process start, CUDA, model build, data load: about 8-15 s measured per step
METRIC_S_PER_MPIX = 1.8  # bootstrap with binning check: about 30 s for 17.7 M proxy pixels (measured)


def _ps(command: str) -> str | None:
    """PowerShell output, or None if the query failed (reported as unknown, never as a pass)."""
    try:
        r = subprocess.run(["powershell.exe", "-NoProfile", "-Command", command], capture_output=True,
                           text=True, timeout=60)
        return r.stdout.strip() if r.returncode == 0 else None
    except Exception:  # pragma: no cover - diagnostic only
        return None


def _sha256(path: Path) -> str:
    with open(path, "rb") as f:  # chunked: a 0.5 GB checkpoint never sits in memory whole
        return hashlib.file_digest(f, "sha256").hexdigest()


def _interp(pair, n, quadratic=False):
    small, large = pair
    t = (n - 405) / (815 - 405)
    if quadratic:  # greedy coreset: iterations and points both grow with n
        return small * (n / 405) ** 2
    return small + (large - small) * t


def system_checks() -> dict:
    sm = system_memory()
    gpu = subprocess.run(["nvidia-smi", "--query-gpu=memory.used,memory.total,utilization.gpu",
                          "--format=csv,noheader,nounits"], capture_output=True, text=True).stdout.strip()
    apps = subprocess.run(["nvidia-smi", "--query-compute-apps=pid,process_name", "--format=csv,noheader"],
                          capture_output=True, text=True).stdout.strip()
    me = {os.getpid(), os.getppid()}
    py = _ps("Get-CimInstance Win32_Process -Filter \"Name='python.exe'\" | ForEach-Object { $_.ProcessId }")
    others = None if py is None else [p for p in py.split() if p.isdigit() and int(p) not in me]
    used, total, util = (x.strip() for x in gpu.split(","))
    return {"commit_free_mb": round(sm["commit_available"] / MB), "commit_limit_mb": round(sm["commit_limit"] / MB),
            "ram_free_mb": round(sm["available"] / MB), "ram_total_mb": round(sm["total"] / MB),
            "page_file": _ps("Get-CimInstance Win32_PageFileSetting | ForEach-Object { \"initial $($_.InitialSize) MB, "
                             "maximum $($_.MaximumSize) MB\" }"),
            "gpu_used_mib": int(used), "gpu_total_mib": int(total), "gpu_util_pct": int(util),
            "gpu_compute_apps": [a.strip() for a in apps.splitlines() if a.strip()],
            "other_python_processes": "unknown" if others is None else len(others),
            "disk_free_gb": round(shutil.disk_usage(ROOT).free / 1e9, 1)}


def integrity_checks() -> dict:
    proto = ROOT / "protocol" / "protocol.json"
    want = (ROOT / "protocol" / "protocol.sha256").read_text().split()[0]
    got = _sha256(proto)
    kept = {}  # the preserved earlier protocol versions must stay byte-identical
    for name in ("protocol_v1_frozen_2026-12-20", "protocol_v2_amendment1_2026-12-20",
                 "protocol_v3_amendment2_2026-12-20"):
        f, h = ROOT / "protocol" / f"{name}.json", ROOT / "protocol" / f"{name}.sha256"
        kept[name] = f.exists() and h.exists() and _sha256(f) == h.read_text().split()[0]
    archived = {}
    if ARCHIVE_MANIFEST.exists():
        for line in ARCHIVE_MANIFEST.read_text(encoding="utf-8").splitlines():
            ah, ap = line.split(maxsplit=1)
            archived[ah] = Path(ap.lstrip("*"))
    bad, n, n_archived = [], 0, 0
    for line in MANIFEST.read_text(encoding="utf-8").splitlines():
        h, path = line.split(maxsplit=1)
        n += 1
        f = ROOT / path.lstrip("*")
        if f.exists():
            if _sha256(f) != h:
                bad.append(path)
        elif h in archived and archived[h].exists() and _sha256(archived[h]) == h:
            n_archived += 1
        else:
            bad.append(path)
    protocol = load_protocol()
    return {"protocol_hash_ok": got == want, "protocol_sha256": got, "kept_protocol_versions_unchanged": kept,
            "trial_files_checked": n, "trial_files_archived_verified": n_archived,
            "trial_files_changed": bad, "generator_version_protocol": protocol["proxy_validation"]["generator_version"],
            "generator_version_code": GENERATOR_VERSION}


def data_checks(categories) -> list[dict]:
    rows = []
    records = read_split(config.DATA_ROOT, config.SPLIT_CSV)
    for c in categories:
        recs = [r for r in records if r.category == c]
        train = [r for r in recs if r.split == "train"]
        test_paths = {r.image for r in recs if r.split == "test"}
        fit_sel, val_sel = split_train_val(len(train), config.VAL_FRACTION, config.SEED)
        heldout = [train[i].image for i in val_sel]
        row = {"category": c, "n_fit": len(fit_sel), "n_heldout": len(val_sel), "train_cache_present": False,
               "proxy_present": False}
        tc = cache_path(training_cache_dir(config.CACHE_DIR), c, config.IMAGE_SIZE) / "meta.json"
        if tc.exists():
            meta = json.loads(tc.read_text(encoding="utf-8"))
            row["train_cache_present"] = True
            row["train_cache_records"] = len(meta["records"])
            row["train_cache_only_train"] = all(r["split"] == "train" and r["label"] == 0 for r in meta["records"])
        pm = proxy_path(c) / "meta.json"
        if pm.exists():
            meta = json.loads(pm.read_text(encoding="utf-8"))
            fp = meta["fingerprint"]
            kinds = Counter(k for k, lab in zip(meta["kinds"], meta["labels"]) if lab)
            row.update({"proxy_present": True, "proxy_generator": fp["generator_version"], "proxy_images": len(meta["labels"]),
                        "proxy_synthetic": sum(meta["labels"]), "proxy_area_px": meta["area_px"],
                        "proxy_families": dict(kinds), "proxy_fallbacks": meta["family_fallbacks"],
                        "proxy_heldout_matches_split": fp["heldout_paths"] == heldout,
                        "proxy_heldout_in_test": len(set(fp["heldout_paths"]) & test_paths),
                        "foreground_fraction_mean": round(sum(meta["foreground_fraction"]) / len(meta["foreground_fraction"]), 3)})
        rows.append(row)
    return rows


def isolation_audit() -> list[str]:
    """Every line of the stage-3 sources that mentions the test split, a test loader or
    trial outputs, so a reader can confirm each is a guard, not a use."""
    pat = re.compile(r"load_category|test_labels|test_masks|test_paths|\"test\"|'test'|results/|RESULTS_DIR|maps_default")
    hits = []
    for f in STAGE3_SOURCES:
        for i, line in enumerate((ROOT / f).read_text(encoding="utf-8").splitlines(), 1):
            if pat.search(line) and f != "src/preflight.py":
                hits.append(f"{f}:{i}: {line.strip()[:150]}")
    return hits


def estimates(protocol, data_rows) -> dict:
    """Estimated time, checkpoint disk and peak commit per job, from trial measurements."""
    rows, total_s, total_disk = [], 0.0, 0.0
    for spec in validation_jobs(protocol):
        fam, cfg = spec["family"], job_config(spec["family"], spec["settings"])
        for d in data_rows:
            n, n_proxy = d["n_fit"], 3 * d["n_heldout"]
            t = TRIAL[fam]
            if fam.startswith("patchcore"):
                ratio = cfg["coreset_ratio"]
                coreset = _interp(t["coreset"], n, quadratic=True) * ratio / 0.1
                fit = (_interp(t["fit"], n) - _interp(t["coreset"], n)) + coreset
                dim = 384 if fam == "patchcore_r18" else 1536
                disk = int(n * 1024 * ratio) * dim * 4
                commit = _interp(t["commit"], n) - (490 if fam == "patchcore_wrn50" else 0) * (n / 815)  # PC-1 fix
                commit -= (1 - ratio / 0.1) * int(n * 1024 * 0.1) * dim * 4 / MB * 2  # smaller bank (GPU + save copy)
            elif fam == "padim":
                dims = cfg["n_dims"]
                passes = 1 if dims <= 128 else 4096 // 512
                fit = _interp(t["fit"], n) * (1 + passes) / 2 * (3 if cfg["backbone"] != "resnet18" else 1)
                disk = 4096 * (dims + dims * dims) * 4
                commit = _interp(t["commit"], n) + (4096 * dims * dims * 4 - 4096 * 100 * 100 * 4) / MB * 2
                commit += 300 if cfg["backbone"] != "resnet18" else 0
            else:
                fit, disk, commit = _interp(t["fit"], n), 22_007_803, _interp(t["commit"], n)
            latency = _interp(t["latency"], n) * (3 if fam == "padim" and cfg["backbone"] != "resnet18" else 1)
            n_maps = 1
            metric = METRIC_S_PER_MPIX * n_proxy * config.IMAGE_SIZE ** 2 / 1e6 * n_maps + 5
            secs = fit + n_proxy * latency / 1000 + metric + 2 * STEP_OVERHEAD_S
            total_s += secs
            total_disk += disk
            rows.append({"family": fam, "job": spec["job"], "category": d["category"], "seconds": round(secs),
                         "checkpoint_mb": round(disk / MB, 1), "peak_commit_mb": round(commit)})
    return {"rows": rows, "total_hours": round(total_s / 3600, 2), "checkpoint_disk_gb": round(total_disk / 1e9, 1)}


def verdict(report: dict) -> list[str]:
    """Every check that failed or could not run; empty means the preflight passed."""
    sysc, integ, bad = report["system"], report["integrity"], []
    if not integ["protocol_hash_ok"]:
        bad.append("protocol.json does not match protocol.sha256")
    for name, ok in integ["kept_protocol_versions_unchanged"].items():
        if not ok:
            bad.append(f"preserved protocol version {name} changed or missing")
    if integ["trial_files_changed"]:
        bad.append(f"{len(integ['trial_files_changed'])} trial files changed")
    if integ["generator_version_protocol"] != integ["generator_version_code"]:
        bad.append("generator version of protocol and code differ")
    if sysc["gpu_compute_apps"]:
        bad.append(f"GPU in use by {sysc['gpu_compute_apps']}")
    if sysc["other_python_processes"] != 0:
        bad.append(f"other Python processes: {sysc['other_python_processes']}")
    for d in report["data"]:
        c = d["category"]
        if not (d["train_cache_present"] and d.get("train_cache_only_train")):
            bad.append(f"{c}: training-only cache missing or not training-only")
        if not d["proxy_present"]:
            bad.append(f"{c}: proxy set missing")
        elif not (d["proxy_heldout_matches_split"] and d["proxy_heldout_in_test"] == 0
                  and d["proxy_generator"] == integ["generator_version_code"]):
            bad.append(f"{c}: proxy set does not match the held-out split or generator")
    dry = report["dry_construct"]
    if dry is None:
        bad.append("dry-construct not run (less than 3000 MB of commit free)")
    elif dry["exit_code"] != 0:
        bad.append("dry-construct failed")
    return bad


def render_report(report: dict) -> str:
    """Markdown summary generated from preflight.json (one unit: decimal GB / MB)."""
    sysc, integ, est = report["system"], report["integrity"], report["estimates"]
    data, bad = report["data"], report["failures"]
    n_held, n_syn = sum(d["n_heldout"] for d in data), sum(d.get("proxy_synthetic", 0) for d in data)
    fams = {}
    for r in est["rows"]:
        a = fams.setdefault((r["family"], r["job"]), [0, 0, 0, 0])
        a[0] += 1
        a[1] += r["seconds"]
        a[2] += r["checkpoint_mb"] * MB / 1e9
        a[3] = max(a[3], r["peak_commit_mb"])
    n_cand = sum(len(j["candidates"]) for j in report["jobs"]) * len(data)
    lines = [f"# Stage-3 preflight ({report['generated']})", "",
             f"**Verdict: {'PASS' if not bad else 'FAIL'}**" + ("" if not bad else ": " + "; ".join(bad)), "",
             "Generated by `src/preflight.py` from `preflight.json`. Checks only: nothing was fitted and no test "
             "image or mask was read.", "",
             "## Measured now", "",
             f"- Free system commit {sysc['commit_free_mb']} MB of {sysc['commit_limit_mb']} MB; "
             f"free RAM {sysc['ram_free_mb']} MB of {sysc['ram_total_mb']} MB; page file {sysc['page_file']}.",
             f"- GPU {sysc['gpu_used_mib']} MiB used of {sysc['gpu_total_mib']} MiB; compute apps: "
             f"{sysc['gpu_compute_apps'] or 'none'}; other Python processes: {sysc['other_python_processes']}; "
             f"free disk {sysc['disk_free_gb']} GB.",
             f"- Protocol SHA-256 `{integ['protocol_sha256']}` matches protocol.sha256: {integ['protocol_hash_ok']}. "
             f"Preserved earlier versions unchanged: {integ['kept_protocol_versions_unchanged']}.",
             f"- Trial files in the manifest: {integ['trial_files_checked']} checked, "
             f"{len(integ['trial_files_changed'])} changed (only the listed files are covered).",
             f"- Generator version: protocol {integ['generator_version_protocol']}, code {integ['generator_version_code']}.",
             f"- Proxy sets: {n_held} held-out normals and {n_syn} synthetic defects over {len(data)} categories.",
             f"- Dry-construct (CPU, random inputs): "
             f"{'not run' if report['dry_construct'] is None else 'exit ' + str(report['dry_construct']['exit_code'])}.",
             "", "## Jobs", "",
             f"{len(report['jobs'])} fits per category x {len(data)} categories = {len(report['jobs']) * len(data)} fits; "
             f"{n_cand} candidate evaluations.", "",
             "## Estimates (from trial measurements; not measured)", "",
             "| Family | Job | Fits | Hours | Checkpoints GB | Max peak commit MB |", "|---|---|---|---|---|---|"]
    for (f, j), (n, secs, gb, pk) in fams.items():
        lines.append(f"| {f} | {j} | {n} | {secs / 3600:.2f} | {gb:.2f} | {pk} |")
    lines += [f"| **total** | | {sum(a[0] for a in fams.values())} | {est['total_hours']:.2f} | "
              f"{est['checkpoint_disk_gb']:.1f} | |", "",
              "Each GPU step starts only with free commit of at least its estimate plus 1000 MB (amendment 2).", ""]
    return "\n".join(lines) + "\n"


def run_preflight(categories) -> int:
    t0 = time.time()
    protocol = load_protocol()
    sysc, integ = system_checks(), integrity_checks()
    data_rows = data_checks(categories)
    jobs = validation_jobs(protocol)
    est = estimates(protocol, data_rows)
    audit = isolation_audit()
    dry = None
    if sysc["commit_free_mb"] >= 3000:
        env = {**os.environ, "OPENBLAS_NUM_THREADS": "1", "CUDA_VISIBLE_DEVICES": ""}  # CPU only
        r = subprocess.run([sys.executable, str(ROOT / "run_validation.py"), "--dry-construct"], capture_output=True,
                           text=True, cwd=ROOT, env=env, timeout=1800)
        dry = {"exit_code": r.returncode, "output": (r.stdout + r.stderr)[-6000:]}
    report = {"generated": time.strftime("%Y-%m-%d %H:%M:%S"), "system": sysc, "integrity": integ, "data": data_rows,
              "jobs": [{"family": j["family"], "job": j["job"], "settings": j["settings"],
                        "candidates": [c["name"] for c in j["candidates"]]} for j in jobs],
              "baselines": {f: baseline_candidate(protocol, f) for f in dict.fromkeys(j["family"] for j in jobs)},
              "estimates": est, "isolation_audit": audit, "dry_construct": dry}
    report["failures"] = verdict(report)
    report["verdict"] = "pass" if not report["failures"] else "fail"
    VALIDATION_DIR.mkdir(parents=True, exist_ok=True)
    atomic_write_json(VALIDATION_DIR / "preflight.json", report)
    (VALIDATION_DIR / "preflight_report.md").write_text(render_report(report), encoding="utf-8")
    print(render_report(report))
    print(f"preflight written in {time.time() - t0:.0f}s: {VALIDATION_DIR / 'preflight.json'}")
    return 0 if report["verdict"] == "pass" else 1
