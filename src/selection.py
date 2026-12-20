"""Stage-3 selection rule of the protocol (protocol/protocol.json, "selection_rule").

For each method family, one setting is chosen for all 12 categories:
- **Proxy score:** per category S = 0.5 * proxy image AUROC + 0.5 * proxy AUPRO@0.3;
  the family score is the mean of S over the categories.
- **Replacing the baseline:** a candidate does so only if the paired bootstrap 95%
  interval of (candidate - baseline) mean S lies entirely above 0. The bootstrap
  uses the same resampled proxy images for every candidate of a category.
- **Several qualify:** take the highest mean S; within 0.002 of each other, the
  one with the lower median inference latency.
- **None qualifies:** keep the baseline.

It reads only results_validation/. A family is selected only when every candidate
has results for every category, all made with the candidate's current settings,
the binding protocol, its generator version and (per category) one proxy set for
all candidates; otherwise the family is reported as not selected, with the reason.
Each family is selected on its own, so one family's missing results never hold
back another's. Torch-free.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from . import config
from .bootstrap import paired_difference, percentile_interval
from .monitor import atomic_write_json
from .validation import VALIDATION_DIR, baseline_candidate, job_config, job_dir, load_protocol, validation_jobs

TIE = 0.002
LABEL = "PROXY VALIDATION (synthetic defects on held-out normals), not test results"


class InconsistentResults(ValueError):
    """Results that cannot be compared or combined under the selection rule."""


def family_candidates(protocol: dict, family: str) -> list[dict]:
    return [{"job": j["job"], "settings": j["settings"], **c}
            for j in validation_jobs(protocol) if j["family"] == family for c in j["candidates"]]


def candidate_scores(root: Path, family: str, cand: dict, categories, expect: dict | None = None,
                     proxies: dict | None = None, codes: set | None = None) -> dict:
    """Exact mean S, per-resample mean S, per-category S and median latency.

    With `expect` (generator_version, protocol_sha256), every result must carry the
    candidate's current settings, that generator version and that protocol hash.
    `proxies` maps each category to the proxy hash every candidate must share (the
    bootstrap pairing assumes one proxy set per category); `codes` collects the code
    hashes of the results used."""
    cfg = job_config(family, cand["settings"])
    s_point, s_samples, per_cat, latency = [], [], {}, []
    for c in categories:
        d = job_dir(root, family, cand["job"], c)
        f = d / "proxy_metrics.json"
        if not f.exists():
            raise FileNotFoundError(f"missing proxy result: {f}")
        rec = json.loads(f.read_text(encoding="utf-8"))
        if expect is not None:
            if rec.get("config") != cfg:
                raise InconsistentResults(f"{f} was made with other settings than {family}/{cand['job']} has now")
            if rec.get("data", {}).get("generator_version") != expect["generator_version"]:
                raise InconsistentResults(f"{f} was scored on another proxy generator version")
            for key in ("provenance", "provenance_at_evaluation"):
                if rec.get(key, {}).get("protocol_sha256") != expect["protocol_sha256"]:
                    raise InconsistentResults(f"{f} was made under another protocol version ({key})")
        if proxies is not None:
            ph = rec.get("proxy_sha256")
            if ph is None or proxies.setdefault(c, ph) != ph:
                raise InconsistentResults(f"{f} was scored on another proxy set than the other candidates of {c}")
        if codes is not None:
            codes.update(rec.get(k, {}).get("code_sha256") for k in ("provenance", "provenance_at_evaluation"))
        boot = np.load(d / "proxy_bootstrap.npz")
        v = cand["variant"]
        point = rec["results"][v]["point"]
        s = 0.5 * point["img_auroc"] + 0.5 * point["aupro"]
        s_point.append(s)
        s_samples.append(0.5 * boot[f"{v}__img_auroc"] + 0.5 * boot[f"{v}__aupro"])
        per_cat[c] = {"S": s, **{k: point[k] for k in ("img_auroc", "img_ap", "pix_auroc", "pix_ap", "aupro")
                                 if k in point}}
        latency.append(rec["latency_ms_median"])
    return {"mean_S": float(np.mean(s_point)), "samples": np.mean(np.stack(s_samples), axis=0),
            "per_category": per_cat, "latency_ms_median": float(np.median(latency))}


def select_family(protocol: dict, family: str, root: Path = VALIDATION_DIR, categories=config.CATEGORIES,
                  expect: dict | None = None, proxies: dict | None = None, codes: set | None = None) -> dict:
    cands = family_candidates(protocol, family)
    base_name = baseline_candidate(protocol, family)
    scores = {c["name"]: candidate_scores(root, family, c, categories, expect, proxies, codes) for c in cands}
    base = scores[base_name]
    table = []
    for c in cands:
        sc = scores[c["name"]]
        row = {"candidate": c["name"], "job": c["job"], "variant": c["variant"], "mean_S": sc["mean_S"],
               "S_ci": percentile_interval(sc["samples"]), "latency_ms_median": sc["latency_ms_median"],
               "baseline": c["name"] == base_name}
        if c["name"] != base_name:
            d = paired_difference(sc["samples"], base["samples"])
            # The difference itself is exact (point values); the bootstrap gives only its interval.
            row.update({"diff_vs_baseline": sc["mean_S"] - base["mean_S"], "diff_ci": d["ci"],
                        "qualifies": bool(d["ci"][0] > 0)})
        table.append(row)
    qualifying = [r for r in table if r.get("qualifies")]
    if len(cands) == 1:
        chosen, reason = base_name, "the only candidate of this family (the protocol lists no alternative)"
    elif not qualifying:
        chosen, reason = base_name, "no candidate's improvement over the baseline has a 95% interval above 0"
    else:
        best = max(r["mean_S"] for r in qualifying)
        near = [r for r in qualifying if best - r["mean_S"] <= TIE]
        pick = min(near, key=lambda r: r["latency_ms_median"])
        chosen = pick["candidate"]
        reason = ("highest mean proxy S among candidates whose improvement interval lies above 0"
                  + (f"; lowest latency among {len(near)} within {TIE}" if len(near) > 1 else ""))
    return {"family": family, "baseline": base_name, "selected": chosen, "reason": reason, "candidates": table,
            "per_category": {n: s["per_category"] for n, s in scores.items()}}


def run_selection(root: Path = VALIDATION_DIR, categories=config.CATEGORIES) -> dict:
    """Select every family whose results are complete and consistent; report the rest
    as not selected. Old selection files are removed first, so none can be mistaken
    for this run's."""
    from .provenance import code_fingerprint
    root = Path(root)
    for name in ("selection.json", "selection.md"):
        (root / name).unlink(missing_ok=True)
    protocol = load_protocol()
    prov = code_fingerprint()
    expect = {"generator_version": protocol["proxy_validation"]["generator_version"],
              "protocol_sha256": prov["protocol_sha256"]}
    proxies, codes = {}, set()
    out = {"label": LABEL, "provenance": prov, "expected": expect, "categories": list(categories),
           "families": {}, "not_selected": {}}
    for f in dict.fromkeys(j["family"] for j in validation_jobs(protocol)):
        try:
            out["families"][f] = select_family(protocol, f, root, categories, expect, proxies, codes)
        except (FileNotFoundError, InconsistentResults) as exc:
            out["not_selected"][f] = str(exc)
    out["inputs"] = {"code_sha256": sorted(c for c in codes if c), "proxy_sha256": proxies}
    atomic_write_json(root / "selection.json", out)
    lines = ["# Stage 3 selection (proxy validation only)", "",
             "Synthetic defects on held-out normal images; these are not test results.", "",
             f"Protocol SHA-256 `{prov['protocol_sha256']}`; code SHA-256 `{prov['code_sha256']}`.", ""]
    for f, r in out["families"].items():
        lines += [f"## {f}: selected `{r['selected']}` (baseline `{r['baseline']}`)", "", r["reason"], "",
                  "| Candidate | mean S | 95% CI | diff vs baseline | 95% CI of diff | qualifies | latency ms |",
                  "|---|---|---|---|---|---|---|"]
        for row in sorted(r["candidates"], key=lambda x: -x["mean_S"]):
            diff = (f"{row['diff_vs_baseline']:+.4f}", f"[{row['diff_ci'][0]:+.4f}, {row['diff_ci'][1]:+.4f}]",
                    "yes" if row["qualifies"] else "no") if not row["baseline"] else ("baseline", "", "")
            lines.append(f"| {row['candidate']} | {row['mean_S']:.4f} | [{row['S_ci'][0]:.4f}, {row['S_ci'][1]:.4f}] | "
                         f"{diff[0]} | {diff[1]} | {diff[2]} | {row['latency_ms_median']:.1f} |")
        lines.append("")
    for f, why in out["not_selected"].items():
        lines += [f"## {f}: NOT SELECTED", "", why, ""]
    (root / "selection.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return out
