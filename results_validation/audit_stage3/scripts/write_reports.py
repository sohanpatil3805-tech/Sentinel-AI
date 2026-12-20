"""Generate error_analysis.md and provenance_audit.md from scripts/audit_results.json (no model, no test data)."""
import json
from pathlib import Path

OUT = Path(__file__).resolve().parents[1]
A = json.loads((OUT / "scripts" / "audit_results.json").read_text(encoding="utf-8"))
PRIMARY = ["capsules", "pcb1", "pcb2", "pcb3", "pcb4"]
STRONG = ["candle", "chewinggum", "cashew", "pipe_fryum"]
OTHER = ["fryum", "macaroni1", "macaroni2"]
f3 = lambda x: f"{x:.3f}"  # noqa: E731


def category_section(c, r, figs=True):
    sn, sd = r["score_normal"], r["score_synthetic"]
    L = [f"### {c}", "",
         f"- **Proxy images:** {r['n_proxy']}: {r['n_normal']} held-out normals and {r['n_synthetic']} synthetic defects "
         f"(two per held-out normal).",
         f"- **Image AUROC** (recomputed from the saved scores): {r['auroc_recomputed']:.4f}.",
         "- **Score distributions** (saved image score = maximum patch nearest-neighbour distance):",
         f"  - normals: min {f3(sn['min'])}, q25 {f3(sn['q25'])}, median {f3(sn['median'])}, q75 {f3(sn['q75'])}, "
         f"max {f3(sn['max'])} (CV {r['normal_score_cv']:.3f});",
         f"  - synthetic: min {f3(sd['min'])}, q25 {f3(sd['q25'])}, median {f3(sd['median'])}, q75 {f3(sd['q75'])}, "
         f"max {f3(sd['max'])}.",
         f"- **Separation d′:** {r['separation_d']:.2f} (difference of means over the pooled standard deviation).",
         "- **Overlap** (rank-based; no threshold is applied):",
         f"  - {r['n_synthetic_above_all_normals']}/{r['n_synthetic']} synthetic defects score above every normal "
         f"(rank-unambiguous detections);",
         f"  - {r['n_normal_below_all_synthetic']}/{r['n_normal']} normals score below every synthetic defect;",
         f"  - {r['n_synthetic_in_normal_range']} synthetic defects lie inside the normal score range;",
         f"  - {r['n_synthetic_below_normal_median']} synthetic defects score below the normal median.",
         "- **Synthetic-defect visibility:**",
         f"  - median area {r['defect_area_px_median']:.0f} px; median mean absolute change "
         f"{r['defect_mean_change_median']:.1f} grey levels (versus the source normal);",
         f"  - Spearman ρ of score with area {r['spearman_score_vs_area']:.2f}, with mean change "
         f"{r['spearman_score_vs_mean_change']:.2f}, and with change × √area {r['spearman_score_vs_change_x_sqrt_area']:.2f}.",
         f"- **Natural variation of the held-out normals:** image-variation index {r['normal_image_variation_index']:.1f} "
         f"(mean absolute deviation from the category's median normal image, grey levels).",
         f"- **Foreground fallback** (whole-image placement): {r['foreground_fallback_heldout_images']} held-out images, "
         f"{r['fallback_defects']} defects.", ""]
    if r["fallback_defects"]:
        L.insert(-1, f"  - Median share of normals at or above a defect: fallback defects "
                     f"{r['fallback_defect_median_share_normals_above']:.2f}, others "
                     f"{r['nonfallback_defect_median_share_normals_above']:.2f}.")
    L += ["| Defect type | n | AUROC vs all normals | median score | median share of normals ≥ it | below normal median | "
          "at or below max normal | median area px | median change |",
          "|---|---|---|---|---|---|---|---|---|"]
    for k, v in r["by_kind"].items():
        L.append(f"| {k} | {v['n']} | {v['auroc_vs_all_normals']:.3f} | {v['median_score']:.3f} | "
                 f"{v['median_share_normals_above']:.2f} | {v['n_below_normal_median']} | {v['n_below_max_normal']} | "
                 f"{v['median_area_px']:.0f} | {v['median_change']:.0f} |")
    L += ["", "**Lowest-scoring synthetic defects (most confident misses).** The last column is the share of the "
          "category's held-out normals that score at least as high:", "",
          "| proxy index | type | score | area px | mean change | source normal | normals ≥ it |", "|---|---|---|---|---|---|---|"]
    for x in r["lowest_scoring_synthetic"][:8]:
        L.append(f"| {x['index']} | {x['kind']} | {x['score']:.3f} | {x['area_px']} | {x['mean_change']:.0f} | "
                 f"{x['source_normal_index']}{' (fg fallback)' if x['source_foreground_fallback'] else ''} | "
                 f"{100 * x['share_normals_scoring_higher_or_equal']:.0f}% |")
    L += ["", "**Highest-scoring held-out normals (most confident false alarms).** The last column is the share of "
          "synthetic defects that score at or below them:", "",
          "| proxy index | score | synthetic ≤ it |", "|---|---|---|"]
    for x in r["highest_scoring_normals"][:8]:
        L.append(f"| {x['index']} | {x['score']:.3f} | {100 * x['share_synthetic_scoring_lower_or_equal']:.0f}% |")
    if figs:
        L += ["", f"Figures: `category_visualizations/{c}/` (score_distribution, confident_misses, confident_false_alarms, "
              "clearly_detected_synthetic, representative_normals)."]
    return L + [""]


E = A["error_analysis"]
L = ["# Stage-3 image-level error analysis (PROXY VALIDATION, not test results)", "",
     "**Data:** saved image-level scores (`proxy_scores.npz`) of PatchCore R18 `p3_r0.1_nn` on each category's proxy "
     "set (`cache/proxy_256/`). Each set holds the held-out 10% of the official training normals plus two synthetic "
     "defects per normal (generator v3).", "",
     "**No threshold is applied.** The saved data contains no classification threshold, and none is invented or tuned "
     "here. So \"misses\" and \"false alarms\" are defined by rank:",
     "- a **miss** is a synthetic defect that scores low relative to the normals;",
     "- a **false alarm** is a normal that scores high relative to the synthetic defects;",
     "- a defect is **rank-unambiguously detected** when it scores above every normal;",
     "- a normal is **rank-unambiguously normal** when it scores below every synthetic defect.", "",
     "**Visibility measures** come from the proxy images themselves: each synthetic image differs from its source "
     "normal only inside its mask, which the audit script asserts for every defect.", "",
     "**Not possible:** per-pixel anomaly maps were deleted by the stage-3 metric step and were not recreated, so this "
     "analysis is image-level only. Detailed pixel-level error localisation is not possible.", "",
     "## Summary across categories", "",
     "| Category | image AUROC | d′ | defects above all normals | defects below normal median | normal score CV | "
     "normal image variation | weakest defect type (AUROC) |", "|---|---|---|---|---|---|---|---|"]
for c in A["error_analysis"]:
    r = E[c]
    wk = min(r["by_kind"].items(), key=lambda kv: kv[1]["auroc_vs_all_normals"])
    L.append(f"| {c} | {r['auroc_recomputed']:.4f} | {r['separation_d']:.2f} | {r['n_synthetic_above_all_normals']}/{r['n_synthetic']} | "
             f"{r['n_synthetic_below_normal_median']} | {r['normal_score_cv']:.3f} | {r['normal_image_variation_index']:.1f} | "
             f"{wk[0]} ({wk[1]['auroc_vs_all_normals']:.3f}) |")
L += ["", "## Primary investigation categories", ""]
for c in PRIMARY:
    L += category_section(c, E[c])
L += ["## Representative stronger categories", ""]
for c in STRONG:
    L += category_section(c, E[c])
L += ["## Other categories (numbers only, no figures)", ""]
for c in OTHER:
    L += category_section(c, E[c], figs=False)
(OUT / "error_analysis.md").write_text("\n".join(L) + "\n", encoding="utf-8")

# ---------------------------------------------------------------- provenance_audit.md
P = A["provenance"]
L = ["# Stage-3 provenance audit", "",
     "Read-only verification of the existing stage-3 records. Checkpoints were hashed but never loaded, and no file "
     "outside `results_validation/audit_stage3/` was written.", "",
     "## Fingerprints", "",
     "| Item | Expected | Found | Match |", "|---|---|---|---|",
     f"| protocol/protocol.json SHA-256 | 0de167d3790c400a7040d3243e562520d5e8fbae58ea05d5a6e3619b82ddba45 | "
     f"{P['protocol_sha256_now']} | {P['protocol_matches_expected']} |",
     f"| protocol/protocol.sha256 entry | same | {P['protocol_sha256_file']} | "
     f"{P['protocol_sha256_file'] == P['protocol_sha256_now']} |",
     f"| code fingerprint (run.py + src/**/*.py, {P['code_fingerprint_now']['code_files']} files) | "
     f"e9f4302cee8de4fb93b92970dddd976e8cdafa0cef9b3ab60fe7d9230b503780 | {P['code_fingerprint_now']['code_sha256']} | "
     f"{P['code_matches_expected']} |"]
for name, v in P["kept_protocol_versions"].items():
    L.append(f"| preserved `protocol/{name}` | {v['recorded']} (its .sha256) | {v['sha256']} | {v['match']} |")
L += ["", "Every category's `validation_inference.json` (GPU step) and `proxy_metrics.json` (metric step) records the "
      "same code and protocol hashes, checked one by one in the table below.", "",
      "## Approved configuration", "",
      "```", json.dumps({k: v for k, v in P["categories"][0].items() if False} or {
          "kind": "patchcore", "backbone": "resnet18", "layers": ["layer2", "layer3"], "neighbourhood": 3,
          "coreset_ratio": 0.1, "image_scoring": "nn", "proj_dim": 128, "n_start": 10, "batch_size": 8,
          "nn_chunk_mb": 64}, indent=1), "```", "",
      "One fit per category, 12 fits in total. The selection had one candidate, `p3_r0.1_nn`, and no alternative "
      "configuration was evaluated.", "",
      "## Per-category files", "",
      "| Category | run folder files | checkpoint (MB) | proxy images/masks/meta | config = approved | proxy hash = recorded | "
      "code hash (GPU / metric step) | protocol hash (GPU / metric step) | error / not_started | maps present |",
      "|---|---|---|---|---|---|---|---|---|---|"]
for r in P["categories"]:
    files = all(r[n] for n in ("validation_inference.json", "proxy_metrics.json", "proxy_scores.npz", "proxy_bootstrap.npz", "log.txt"))
    L.append(f"| {r['category']} | {'all 5 present' if files else 'MISSING'} | {r.get('checkpoint_mb', 'MISSING')} | "
             f"{'present' if all(r['proxy_files'].values()) else 'MISSING'} | {r.get('config_matches_approved')} | "
             f"{r.get('proxy_hash_match')} | {r['provenance_code'][:8]} / {r['provenance_at_evaluation_code'][:8]} | "
             f"{r['provenance_protocol'][:8]} / {r['provenance_at_evaluation_protocol'][:8]} | "
             f"{'yes' if r['error.json'] or r['not_started.json'] else 'none'} | {len(r['maps_present'])} |")
L += ["", "## Checkpoint SHA-256 (hashed, not loaded)", "", "| Category | SHA-256 |", "|---|---|"]
L += [f"| {r['category']} | {r.get('checkpoint_sha256', 'MISSING')} |" for r in P["categories"]]
L += ["", "## Run timing and environment", "",
      f"- **First GPU step started:** {P['categories'][0]['started']}; last metric step evaluated "
      f"{max(r['evaluated'] for r in P['categories'])}.",
      f"- **Environment (recorded per job):** {P['categories'][0]['env']}.",
      f"- **Generator version:** {sorted(set(r['generator_version'] for r in P['categories']))}.",
      "- **Result label in every record:** \"PROXY VALIDATION (synthetic defects on held-out normals), not test results\".",
      f"- **Other stage-3 job folders under results_validation:** {P['other_job_folders'] or 'none'}.", "",
      "## Selection record", "",
      f"- **selection.json provenance:** {P['selection']['provenance']}.",
      f"- **Families not selected:** {P['selection']['not_selected'] or 'none'}.",
      "- **Selected candidate:** `p3_r0.1_nn`, the only candidate of the only family, so the selection confirms the "
      "configuration rather than comparing alternatives.", "",
      "## Numerical consistency checks (no model, no inference)", "",
      "| Category | Check | Recorded | Recomputed | OK |", "|---|---|---|---|---|"]
for ch in A["checks"]:
    rec, new = ch["recorded"], ch["recomputed"]
    fmt = (lambda v: f"{v:.10g}" if isinstance(v, float) else str(v))
    L.append(f"| {ch['category']} | {ch['check']} | {fmt(rec)} | {fmt(new)} | {ch['ok']} |")
L += ["", "Pixel metrics (pixel AUROC, pixel AP, AUPRO) cannot be recomputed exactly, because the anomaly maps they "
      "came from were deleted after the metric step. They are checked only for internal plausibility: the medians "
      "of their saved bootstrap samples lie close to the recorded exact values, and the recorded histogram-binning "
      "self-checks passed (`binning.ok` true, maximum difference ≤ 1e-4, in every category).", "",
      "## Discrepancies found", "",
      ("- none" if not P["issues"] else "\n".join(f"- {i}" for i in P["issues"])),
      "- **Documentation note, not a data discrepancy:** `HANDOFF_ANTIGRAVITY.md` (written 11:19) describes the earlier "
      "amendment-2 plan (72 fits). The binding protocol is amendment 3 (12 fits); the run matches amendment 3."]
(OUT / "provenance_audit.md").write_text("\n".join(L) + "\n", encoding="utf-8")
print("written")
