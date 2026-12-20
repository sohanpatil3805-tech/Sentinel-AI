"""Run the VisA anomaly-detection experiments (official one-class split).

    python run.py --categories pipe_fryum pcb3      # the trial run
    python run.py                                    # all methods, all 12 categories

Everything runs one step at a time, each step in its own short-lived process:
  prepare  decode the category's images once into a uint8 cache   (no torch)
  job      fit, score held-out normals and the test split          (the only GPU step)
  evaluate thresholds from held-out normals, metrics               (no torch)
  report   results/summary.md and results/figures/<category>.png   (no torch)
Only one process uses the GPU at any time. This driver imports neither numpy
nor torch, so it holds almost no memory, and it runs src/sysmon.py, which logs
GPU memory and system RAM and commit every second to results/system_trace.csv.

Finished jobs (metrics.json) are skipped on the next run; an interrupted job
resumes from its checkpoint. A job that ran out of memory is not rerun with
the same settings: change them with --set, or pass --retry-failed.
"""
from __future__ import annotations

import argparse
import collections
import json
import os
import subprocess
import sys
import time
from pathlib import Path

from src import config
from src.monitor import write_step_failure

HERE = Path(__file__).resolve().parent
SELF = [sys.executable, "-u", str(Path(__file__).resolve())]


def _overrides_for(method: str, items: list[str]) -> list[str]:
    out = []
    for item in items:
        target, dot, rest = item.partition(".")
        if not dot or target not in config.METHODS:
            raise SystemExit(f"--set expects METHOD.KEY=VALUE, got {item!r}")
        if target == method:
            out.append(rest)
    return out


def _blocking_failure(results_dir: Path, method: str, category: str, cfg: dict) -> dict | None:
    """The recorded failure if this job ran out of memory with exactly these
    settings: rerunning it unchanged would fail the same way."""
    f = Path(results_dir) / method / category / "error.json"
    if not f.exists():
        return None
    rec = json.loads(f.read_text(encoding="utf-8"))
    return rec if rec.get("kind") == "memory" and rec.get("config") == cfg else None


def _gpu_part_done(results_dir: Path, method: str, category: str, cfg: dict) -> bool:
    f = Path(results_dir) / method / category / "inference.json"
    return f.exists() and json.loads(f.read_text(encoding="utf-8")).get("config") == cfg


def _step_env() -> dict:
    # OpenBLAS (used by numpy) commits a buffer for every CPU thread: about 1.2 GB on this
    # 20-thread CPU, in every process. Nothing here needs multi-threaded numpy BLAS.
    return {**os.environ, "PYTHONIOENCODING": "utf-8", "PYTHONUNBUFFERED": "1",
            "OPENBLAS_NUM_THREADS": os.environ.get("OPENBLAS_NUM_THREADS", "1")}


def _record_unrecorded_failure(results_dir: Path, method: str, category: str, cfg: dict, step: str,
                               exit_code: int, tail, started: float) -> dict | None:
    """If a failed step left no error.json of its own (written after `started`),
    record one from the driver, so the failure is reported and, when memory
    caused it, an identical rerun is refused."""
    f = Path(results_dir) / method / category / "error.json"
    if f.exists() and f.stat().st_mtime >= started:
        return None
    return write_step_failure(f.parent, method, category, cfg, step, exit_code, list(tail))


def _run_logged(cmd: list[str], log_path: Path, tail=None) -> int:
    log_path.parent.mkdir(parents=True, exist_ok=True)
    env = _step_env()
    with open(log_path, "a", encoding="utf-8") as log:
        log.write(f"\n===== {time.strftime('%Y-%m-%d %H:%M:%S')} {' '.join(cmd)}\n")
        proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, env=env, cwd=HERE,
                                text=True, encoding="utf-8", errors="replace")
        for line in proc.stdout:
            sys.stdout.write(line)
            sys.stdout.flush()
            log.write(line)
            log.flush()
            if tail is not None:
                tail.append(line)
        return proc.wait()


def _single_step(args) -> int:
    """Inside a step process."""
    if args.job:
        from src.experiment import run_job
        method, category = args.job
        run_job(method, category, args.results_dir, args.checkpoint_dir,
                _overrides_for(method, args.overrides), args.force)
    elif args.evaluate:
        from src.evaluate import evaluate_job
        evaluate_job(args.evaluate[0], args.evaluate[1], args.results_dir)
    elif args.prepare:
        from src.data import ensure_cache, read_split
        records = read_split(config.DATA_ROOT, config.SPLIT_CSV, [args.prepare])
        ensure_cache(config.DATA_ROOT, records, args.prepare, config.IMAGE_SIZE, config.CACHE_DIR)
    elif args.report:
        from src.report import write_summary
        from src.visualize import category_figure
        write_summary(args.results_dir)
        figure = category_figure(args.results_dir, args.report)
        if figure:
            print(f"[figure] {figure}")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--categories", nargs="+", default=list(config.CATEGORIES), choices=config.CATEGORIES)
    ap.add_argument("--methods", nargs="+", default=list(config.METHODS), choices=list(config.METHODS))
    ap.add_argument("--results-dir", type=Path, default=config.RESULTS_DIR)
    ap.add_argument("--checkpoint-dir", type=Path, default=config.CHECKPOINT_DIR)
    ap.add_argument("--set", dest="overrides", action="append", default=[], metavar="METHOD.KEY=VALUE",
                    help="change a method setting, e.g. --set cae.iterations=200")
    ap.add_argument("--force", action="store_true", help="redo finished jobs from scratch")
    ap.add_argument("--retry-failed", action="store_true",
                    help="rerun jobs that ran out of memory even if their settings are unchanged")
    ap.add_argument("--no-sysmon", action="store_true", help="do not log GPU memory and system RAM")
    ap.add_argument("--job", nargs=2, metavar=("METHOD", "CATEGORY"), help=argparse.SUPPRESS)
    ap.add_argument("--evaluate", nargs=2, metavar=("METHOD", "CATEGORY"), help=argparse.SUPPRESS)
    ap.add_argument("--prepare", metavar="CATEGORY", help=argparse.SUPPRESS)
    ap.add_argument("--report", metavar="CATEGORY", help=argparse.SUPPRESS)
    args = ap.parse_args()
    if args.job or args.evaluate or args.prepare or args.report:
        return _single_step(args)

    for item in args.overrides:
        _overrides_for("", [item])  # validate before starting anything
    common = ["--results-dir", str(args.results_dir), "--checkpoint-dir", str(args.checkpoint_dir)]
    for item in args.overrides:
        common += ["--set", item]
    logs = args.results_dir / "logs"
    sysmon = None
    if not args.no_sysmon:
        sysmon = subprocess.Popen([sys.executable, "-m", "src.sysmon", str(args.results_dir / "system_trace.csv")],
                                  cwd=HERE, env=_step_env(), stdin=subprocess.PIPE, stdout=subprocess.DEVNULL,
                                  stderr=subprocess.DEVNULL)
    failures, t_start = [], time.perf_counter()
    try:
        for category in args.categories:
            if _run_logged(SELF + ["--prepare", category], logs / f"prepare_{category}.txt") != 0:
                failures.append(f"prepare/{category}")
                continue
            for method in args.methods:
                job_log = args.results_dir / method / category / "log.txt"
                cfg = config.method_config(method, _overrides_for(method, args.overrides))
                done = args.results_dir / method / category / "metrics.json"
                if done.exists() and not args.force:
                    old = json.loads(done.read_text(encoding="utf-8")).get("config")
                    note = "" if old == cfg else (" -- WARNING: it used other settings than this run; summary.md "
                                                  "marks such rows, rerun it with --force to make them match")
                    print(f"[skip] {method}/{category} finished earlier{note}", flush=True)
                    continue
                blocked = None if args.retry_failed else _blocking_failure(args.results_dir, method, category, cfg)
                if blocked:
                    print(f"[skip] {method}/{category} ran out of memory with these settings during "
                          f"{blocked['phase']} ({blocked['exception']}). Change them with --set "
                          f"{method}.KEY=VALUE or pass --retry-failed.", flush=True)
                    failures.append(f"{method}/{category}")
                    continue
                print(f"\n===== {method} / {category} =====", flush=True)
                t0 = time.perf_counter()
                rc, step = 0, "job"
                tail = collections.deque(maxlen=40)
                started = time.time()
                if args.force or not _gpu_part_done(args.results_dir, method, category, cfg):
                    rc = _run_logged(SELF + ["--job", method, category] + common + (["--force"] if args.force else []),
                                     job_log, tail)
                if rc == 0:
                    step = "evaluate"
                    rc = _run_logged(SELF + ["--evaluate", method, category] + common, job_log, tail)
                if rc != 0:
                    rec = _record_unrecorded_failure(args.results_dir, method, category, cfg, step, rc, tail, started)
                    if rec:
                        print(f"[recorded] {method}/{category}: {step} step exited with {rc} without recording "
                              f"why; wrote error.json (kind {rec['kind']})", flush=True)
                print(f"===== {method} / {category}: {'ok' if rc == 0 else f'FAILED (exit {rc})'} "
                      f"in {time.perf_counter() - t0:.0f}s", flush=True)
                if rc != 0:
                    failures.append(f"{method}/{category}")
            _run_logged(SELF + ["--report", category] + common, logs / "report.txt")
    finally:
        if sysmon is not None:
            sysmon.stdin.close()  # end of input: the monitor exits
            try:
                sysmon.wait(timeout=15)
            except subprocess.TimeoutExpired:
                sysmon.kill()

    print(f"\nall done in {time.perf_counter() - t_start:.0f}s; summary: {args.results_dir / 'summary.md'}")
    if failures:
        print("failed or skipped jobs: " + ", ".join(failures))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
