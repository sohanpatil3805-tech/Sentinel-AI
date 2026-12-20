"""Stage 3 of the protocol: proxy-validation search (protocol/protocol.json).

    python run_validation.py --preflight      # checks only: no fitting, no test data
    python run_validation.py                  # the search (only after approval)

Steps run one at a time, each in its own process, as in run.py:
- **prepare:** training-only image cache and the proxy validation set (no torch);
- **job:** fit one candidate and score the proxy set (the only GPU step);
- **evaluate:** proxy metrics and paired bootstrap samples (no torch);
- **select:** the protocol's selection rule (no torch), each family on its own.

Test images are never decoded in stage 3. Outputs go to results_validation/ and
stage-3 checkpoints to checkpoints/validation/; trial results in results/ are not
touched.

**Order:** PaDiM and both PatchCores for every category first, then the CAE baseline.

**Resume:** finished jobs are skipped on rerun, but only if their results were made
with the job's current settings and the current proxy set.

**Memory (protocol memory_rules, amendment 2):**
- at least about 5000 MB of free system commit before the run starts;
- before every GPU or metric step, free commit of at least the step's estimated peak
  (results_validation/preflight.json) plus 1000 MB;
- the driver waits up to 20 min for either; if commit stays short, the run stops
  without starting the step, and the step is recorded as not started;
- the run also stops after any memory failure; a memory failure is never retried
  with identical settings.
"""
from __future__ import annotations

import os

# OpenBLAS commits a buffer per CPU thread when numpy or scipy loads (about 1.2 GB on this
# 20-thread CPU); the driver imports numpy, so this must come before any import that loads it.
os.environ["OPENBLAS_NUM_THREADS"] = "1"

import argparse  # noqa: E402
import collections  # noqa: E402
import json  # noqa: E402
import subprocess  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
from pathlib import Path  # noqa: E402

import run as trial_driver  # noqa: E402  step runner, failure recording and same-settings guard
from src import config  # noqa: E402
from src.monitor import MB, atomic_write_json, system_memory  # noqa: E402
from src.validation import (VALIDATION_DIR, job_config, job_dir, load_protocol, proxy_sha256,  # noqa: E402
                            validation_jobs)

HERE = Path(__file__).resolve().parent
SELF = [sys.executable, "-u", str(Path(__file__).resolve())]
MIN_FREE_COMMIT_MB = 5000  # protocol memory rule: before stage 3 starts
GATE_MARGIN_MB = 1000  # amendment 2: per-step margin above the estimated peak
GATE_WAIT_S = 20 * 60
GATE_POLL_S = 30
METRIC_MB_PER_PROXY_IMAGE = 7.5  # metric step: about 1 GB at 135 proxy images, 1.9 GB at 270 (measured)


def _step(args) -> int:
    if args.prepare:
        from src.data import ensure_training_cache, read_split
        from src.synthetic import ensure_proxy
        recs = read_split(config.DATA_ROOT, config.SPLIT_CSV, [args.prepare])
        ensure_training_cache(config.DATA_ROOT, recs, args.prepare, config.IMAGE_SIZE, config.CACHE_DIR)
        ensure_proxy(args.prepare)
    elif args.job:
        from src.validation import run_validation_job
        run_validation_job(*args.job)
    elif args.evaluate:
        from src.validation import evaluate_validation_job
        evaluate_validation_job(*args.evaluate)
    elif args.select:
        from src.selection import run_selection
        out = run_selection()
        for f, r in out["families"].items():
            print(f"{f}: selected {r['selected']} (baseline {r['baseline']}): {r['reason']}")
        for f, why in out["not_selected"].items():
            print(f"{f}: NOT SELECTED: {why}")
        return 1 if out["not_selected"] else 0
    elif args.dry_construct:
        _dry_construct()
    return 0


def _dry_construct() -> None:
    """Build every job's model on the CPU and run one prediction on random images
    with a random bank or Gaussians: checks each configuration end to end with no
    data and no fitting."""
    import torch

    from src.methods import build_method
    torch.manual_seed(0)
    x = (torch.rand(2, 3, config.IMAGE_SIZE, config.IMAGE_SIZE) * 255).to(torch.uint8)
    for spec in validation_jobs(load_protocol()):
        cfg = job_config(spec["family"], spec["settings"])
        m = build_method(cfg, torch.device("cpu"), config.SEED, config.IMAGE_SIZE, config.BLUR_SIGMA)
        kind = cfg["kind"]
        if kind == "padim":
            e = m._embed(x)
            p, d = e.shape[1], e.shape[2]
            m.mean = torch.zeros(p, d)
            m.precision = torch.eye(d).expand(p, d, d).contiguous()
        elif kind == "patchcore":
            e = m._flat(m._embed(x))
            m.bank = e[torch.randperm(len(e))[:512]].clone()
            m.bank_sq = m.bank.pow(2).sum(1)
        else:
            m.model.eval()
        out = m.predict_batch(x)
        shapes = {v: (tuple(s.shape), tuple(mp.shape)) for v, (s, mp) in out.items()}
        expected = {c["variant"] for c in spec["candidates"]}
        assert expected <= set(out), (spec, list(out))
        print(f"OK {spec['family']:16} {spec['job']:14} variants {sorted(out)} shapes {shapes} "
              f"(feature dims {getattr(m, 'dim', None) or (d if kind == 'padim' else '-')})", flush=True)
        del m


def _wait_for_commit(need_mb: float, what: str) -> tuple[bool, float]:
    """Wait, at most GATE_WAIT_S, until free system commit is at least need_mb."""
    deadline, waiting = time.monotonic() + GATE_WAIT_S, False
    while True:
        free = system_memory()["commit_available"] / MB
        if free >= need_mb:
            if waiting:
                print(f"[gate] {what}: {free:.0f} MB of commit free now; starting", flush=True)
            return True, free
        if time.monotonic() >= deadline:
            return False, free
        if not waiting:
            print(f"[gate] {what}: {free:.0f} MB of commit free, needs {need_mb:.0f} MB; waiting up to "
                  f"{GATE_WAIT_S // 60} min", flush=True)
            waiting = True
        time.sleep(GATE_POLL_S)


def _step_estimates(protocol: dict) -> dict:
    """Estimated peak commit (MB) of each GPU step and metric step, from the preflight
    written for this protocol version; the run refuses to start without it."""
    f = VALIDATION_DIR / "preflight.json"
    from src.provenance import sha256_file
    from src.validation import PROTOCOL_FILE
    if not f.exists():
        raise SystemExit("results_validation/preflight.json is missing: run `python run_validation.py --preflight`")
    pre = json.loads(f.read_text(encoding="utf-8"))
    if pre["integrity"]["protocol_sha256"] != sha256_file(PROTOCOL_FILE):
        raise SystemExit("preflight.json was written for another protocol version: rerun --preflight")
    if pre.get("verdict") != "pass":
        raise SystemExit(f"the preflight did not pass ({pre.get('failures')}): fix that and rerun --preflight")
    gpu = {(r["family"], r["job"], r["category"]): r["peak_commit_mb"] for r in pre["estimates"]["rows"]}
    metric = {d["category"]: METRIC_MB_PER_PROXY_IMAGE * 3 * d["n_heldout"] for d in pre["data"]}
    missing = [(j["family"], j["job"]) for j in validation_jobs(protocol)
               if not any(k[:2] == (j["family"], j["job"]) for k in gpu)]
    if missing:
        raise SystemExit(f"preflight.json has no estimate for {missing}: rerun --preflight")
    return {"gpu": gpu, "metric": metric}


def _not_started(out: Path, step: str, need: float, free: float) -> None:
    atomic_write_json(out / "not_started.json", {
        "step": step, "reason": "insufficient free system commit (amendment 2 gate); not a memory failure",
        "needed_mb": round(need), "free_mb": round(free), "waited_s": GATE_WAIT_S,
        "time": time.strftime("%Y-%m-%d %H:%M:%S")})


def _failure_kind(out: Path) -> str | None:
    f = out / "error.json"
    return json.loads(f.read_text(encoding="utf-8")).get("kind") if f.exists() else None


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--preflight", action="store_true", help="checks only; no fitting")
    ap.add_argument("--categories", nargs="+", default=list(config.CATEGORIES), choices=config.CATEGORIES)
    ap.add_argument("--families", nargs="+", default=None)
    ap.add_argument("--retry-failed", action="store_true")
    ap.add_argument("--prepare", metavar="CATEGORY", help=argparse.SUPPRESS)
    ap.add_argument("--job", nargs=3, metavar=("FAMILY", "JOB", "CATEGORY"), help=argparse.SUPPRESS)
    ap.add_argument("--evaluate", nargs=3, metavar=("FAMILY", "JOB", "CATEGORY"), help=argparse.SUPPRESS)
    ap.add_argument("--select", action="store_true", help=argparse.SUPPRESS)
    ap.add_argument("--dry-construct", action="store_true", help=argparse.SUPPRESS)
    args = ap.parse_args()
    if args.prepare or args.job or args.evaluate or args.select or args.dry_construct:
        return _step(args)
    if args.preflight:
        from src.preflight import run_preflight
        return run_preflight(args.categories)

    protocol = load_protocol()
    from src.validation import check_protocol_consistency
    check_protocol_consistency(protocol)
    est = _step_estimates(protocol)
    ok, free = _wait_for_commit(MIN_FREE_COMMIT_MB, "stage 3 start")
    if not ok:
        raise SystemExit(f"only {free:.0f} MB of system commit is free after {GATE_WAIT_S // 60} min; the protocol "
                         f"requires about {MIN_FREE_COMMIT_MB} MB before stage 3 starts. Nothing was started.")
    jobs = [j for j in validation_jobs(protocol) if args.families is None or j["family"] in args.families]
    order = [(j, c) for c in args.categories for j in jobs if j["family"] != "cae"] + \
            [(j, c) for c in args.categories for j in jobs if j["family"] == "cae"]
    logs = VALIDATION_DIR / "logs"
    sysmon = subprocess.Popen([sys.executable, "-m", "src.sysmon", str(VALIDATION_DIR / "system_trace.csv")],
                              cwd=HERE, env=trial_driver._step_env(), stdin=subprocess.PIPE,
                              stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    failures, stopped, t_start = [], None, time.perf_counter()
    try:
        prepared = {}
        for c in args.categories:
            if trial_driver._run_logged(SELF + ["--prepare", c], logs / f"prepare_{c}.txt") != 0:
                failures.append(f"prepare/{c}")
            else:
                prepared[c] = proxy_sha256(c)
        for spec, c in order:
            fam, job = spec["family"], spec["job"]
            if c not in prepared:
                print(f"[skip] {fam}/{job}/{c}: the prepare step of {c} failed", flush=True)
                failures.append(f"{fam}/{job}/{c} (prepare failed)")
                continue
            out = job_dir(VALIDATION_DIR, fam, job, c)
            cfg = job_config(fam, spec["settings"])
            pm = out / "proxy_metrics.json"
            if pm.exists():
                rec = json.loads(pm.read_text(encoding="utf-8"))
                if rec.get("config") == cfg and rec.get("proxy_sha256") == prepared[c]:
                    print(f"[skip] {fam}/{job}/{c} finished earlier", flush=True)
                    continue
                print(f"[rerun] {fam}/{job}/{c}: saved results were made with other settings or another proxy set",
                      flush=True)
            blocked = None if args.retry_failed else trial_driver._blocking_failure(VALIDATION_DIR, f"{fam}/{job}", c, cfg)
            if blocked:
                print(f"[skip] {fam}/{job}/{c} ran out of memory with these settings ({blocked['phase']})", flush=True)
                failures.append(f"{fam}/{job}/{c}")
                continue
            print(f"\n===== {fam} / {job} / {c} =====", flush=True)
            t0, tail, started, step, rc = time.perf_counter(), collections.deque(maxlen=40), time.time(), "job", 0
            (out / "not_started.json").unlink(missing_ok=True)
            inf = out / "validation_inference.json"
            rec = json.loads(inf.read_text(encoding="utf-8")) if inf.exists() else {}
            gpu_done = (rec.get("config") == cfg and rec.get("proxy_sha256") == prepared[c]
                        and all((out / f"proxy_maps_{m}.npy").exists() for m in set(rec.get("map_of", {}).values())))
            if not gpu_done:
                need = est["gpu"][(fam, job, c)] + GATE_MARGIN_MB
                ok, free = _wait_for_commit(need, f"{fam}/{job}/{c} GPU step")
                if not ok:
                    _not_started(out, "job", need, free)
                    stopped = f"{fam}/{job}/{c} GPU step not started: {free:.0f} MB of commit free, {need:.0f} MB needed"
                    break
                rc = trial_driver._run_logged(SELF + ["--job", fam, job, c], out / "log.txt", tail)
            if rc == 0:
                step = "evaluate"
                need = est["metric"][c] + GATE_MARGIN_MB
                ok, free = _wait_for_commit(need, f"{fam}/{job}/{c} metric step")
                if not ok:
                    _not_started(out, "evaluate", need, free)
                    stopped = f"{fam}/{job}/{c} metric step not started: {free:.0f} MB of commit free, {need:.0f} MB needed"
                    break
                rc = trial_driver._run_logged(SELF + ["--evaluate", fam, job, c], out / "log.txt", tail)
            if rc != 0:
                trial_driver._record_unrecorded_failure(VALIDATION_DIR, f"{fam}/{job}", c, cfg, step, rc, tail, started)
                failures.append(f"{fam}/{job}/{c}")
            print(f"===== {fam} / {job} / {c}: {'ok' if rc == 0 else f'FAILED (exit {rc})'} in "
                  f"{time.perf_counter() - t0:.0f}s", flush=True)
            if rc != 0 and _failure_kind(out) == "memory":
                stopped = f"memory failure in {fam}/{job}/{c} ({step} step)"
                break
        if stopped is None:
            if trial_driver._run_logged(SELF + ["--select"], logs / "select.txt") != 0:
                failures.append("select (see results_validation/selection.md and logs/select.txt)")
    finally:
        sysmon.stdin.close()
        try:
            sysmon.wait(timeout=15)
        except subprocess.TimeoutExpired:
            sysmon.kill()
    took = f"{time.perf_counter() - t_start:.0f}s"
    if stopped:
        print(f"\nstage 3 STOPPED after {took}: {stopped}. Finished jobs are kept and skipped on rerun.")
        return 2
    print(f"\nstage 3 done in {took}" + (f"; failed or skipped: {', '.join(failures)}" if failures
                                          else "; selection in results_validation/selection.md"))
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
