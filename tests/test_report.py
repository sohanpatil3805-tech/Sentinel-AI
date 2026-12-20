import json

from src.report import write_summary


def _record(category, cfg, auroc):
    m = {"image": {"auroc": auroc, "ap": 0.9, "f1": 0.8, "recall": 0.7, "fpr": 0.01},
         "pixel": {"auroc": 0.98, "ap": 0.5, "aupro": 0.9, "f1": 0.4}}
    phase = {"gpu_peak_reserved_mb": 100.0, "seconds": 1.0}
    return {"method": "cae", "category": category, "primary_variant": "ssim", "config": cfg,
            "results": {"ssim": m}, "fit": phase,
            "resources": {"val": phase, "test": {**phase, "latency_ms_median": 5.0},
                          "process_peak_ram_mb": 1.0, "process_peak_commit_mb": 2.0, "model_mb": 3.0}}


def test_rows_with_other_settings_are_marked_and_left_out_of_means(tmp_path):
    base = {"kind": "cae", "batch_size": 8}
    for cat, cfg, auroc in [("a", base, 0.8), ("b", base, 0.9), ("c", {**base, "batch_size": 4}, 0.1)]:
        d = tmp_path / "cae" / cat
        d.mkdir(parents=True)
        (d / "metrics.json").write_text(json.dumps(_record(cat, cfg, auroc)), encoding="utf-8")
    write_summary(tmp_path)
    md = (tmp_path / "summary.md").read_text(encoding="utf-8")
    assert "| c | cae (other settings) |" in md
    assert "| mean of 2 | cae | 0.850 |" in md  # mean of a and b only
    assert "c / cae: batch_size: 8 -> 4" in md
