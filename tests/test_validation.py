import json

import numpy as np
import pytest
import torch

from src import config
from src.methods.padim import fit_gaussians
from src.methods.patchcore import reweighted_image_scores
from src.validation import (baseline_candidate, check_protocol_consistency, job_config, job_dir, load_protocol,
                            validation_jobs)


def test_blockwise_padim_fit_equals_single_block():
    g = torch.Generator().manual_seed(0)
    data = torch.randn(30, 7, 5, generator=g) * 2 + 3  # [images, positions, dims]
    batches = lambda: (data[s:s + 8] for s in range(0, len(data), 8))  # noqa: E731
    m1, p1 = fit_gaussians(batches, 0.01, chunk=2)
    m2, p2 = fit_gaussians(batches, 0.01, chunk=2, position_chunk=3)  # blocks of 3, 3, 1 positions
    assert torch.equal(m1, m2) and torch.equal(p1, p2)


@pytest.mark.parametrize("block,chunk", [(32, 24), (16, 32), (24, 5), (64, 7)])
def test_padim_block_and_inverse_chunk_need_not_divide(block, chunk):
    """Review finding methods-3: the inverse slice is clipped to its block, so any block
    and chunk sizes give the single-block result (and nothing is broadcast)."""
    g = torch.Generator().manual_seed(2)
    data = torch.randn(40, 64, 4, generator=g) * 2 + 1
    batches = lambda: (data[s:s + 9] for s in range(0, len(data), 9))  # noqa: E731
    m1, p1 = fit_gaussians(batches, 0.01, chunk=64)
    m2, p2 = fit_gaussians(batches, 0.01, chunk=chunk, position_chunk=block)
    assert torch.equal(m1, m2)
    torch.testing.assert_close(p2, p1, rtol=1e-6, atol=1e-6)


def test_padim_per_layer_selection_equals_select_after_concat():
    """Review finding methods-1: selecting each layer's channels before nearest
    upsampling gives bitwise the embedding of concatenating every channel first."""
    import torch.nn.functional as F

    from src.methods.padim import PaDiM

    class FakeBackbone:  # WRN50 channel counts and layer1/2/3 strides, random features
        layers, channels = ("layer1", "layer2", "layer3"), [256, 512, 1024]

        def __call__(self, x):
            gen = torch.Generator().manual_seed(int(x.sum()))
            return {n: torch.randn(len(x), c, 16 // 2 ** i, 16 // 2 ** i, generator=gen)
                    for i, (n, c) in enumerate(zip(self.layers, self.channels))}

    m = PaDiM.__new__(PaDiM)  # no weights needed
    m.backbone = FakeBackbone()
    picks = [torch.randperm(1792, generator=torch.Generator().manual_seed(s))[:100].sort().values for s in range(4)]
    picks += [torch.arange(10), torch.arange(1700, 1792)]  # every channel from one layer
    for idx in picks:
        m.channel_idx = idx
        m._set_layer_index()
        x = torch.full((2, 3, 64, 64), 7, dtype=torch.uint8)
        feats = m.backbone(x)
        parts = [feats["layer1"]] + [F.interpolate(feats[n], size=(16, 16), mode="nearest") for n in ("layer2", "layer3")]
        want = torch.cat(parts, 1).index_select(1, idx).flatten(2).transpose(1, 2)
        assert torch.equal(m._embed(x), want)
        assert m.grid == (16, 16)


def test_reweighting_matches_paper_equation_7():
    g = torch.Generator().manual_seed(1)
    bank = torch.randn(60, 6, generator=g)
    queries = torch.randn(4, 10, 6, generator=g) * 1.5
    dist = torch.cdist(queries.reshape(-1, 6).double(), bank.double()).reshape(4, 10, 60)
    patch = dist.min(-1).values.float()
    got = reweighted_image_scores(queries, patch, bank, bank.pow(2).sum(1), b=9)
    for i in range(4):
        j = int(patch[i].argmax())
        q, s_star = queries[i, j].double(), patch[i, j].double()
        m_idx = int(torch.cdist(q[None], bank.double()).argmin())
        nb = torch.cdist(bank[m_idx][None].double(), bank.double())[0].argsort()[:9]  # m* first (distance 0)
        assert int(nb[0]) == m_idx
        d = torch.cdist(q[None], bank[nb].double())[0]
        want = (1 - torch.exp(d[0]) / torch.exp(d).sum()) * s_star
        assert got[i].item() == pytest.approx(want.item(), rel=1e-5)


def test_jobs_and_candidates_follow_the_protocol():
    p = load_protocol()
    jobs = validation_jobs(p)
    count = {f: sum(j["family"] == f for j in jobs) for f in ("padim", "patchcore_r18", "patchcore_wrn50", "cae")}
    assert count == {"padim": 0, "patchcore_r18": 1, "patchcore_wrn50": 0, "cae": 0}  # amendment 3
    assert sum(len(j["candidates"]) for j in jobs) == 1
    assert [j["job"] for j in jobs if j["family"] == "patchcore_r18"] == ["p3_r0.1"]
    assert jobs[0]["candidates"] == [{"name": "p3_r0.1_nn", "variant": "default"}]
    assert baseline_candidate(p, "patchcore_r18") == "p3_r0.1_nn"
    pc = job_config("patchcore_r18", jobs[0]["settings"])
    assert pc == config.METHODS["patchcore_r18"]  # amendment 4: the stage-3 job changes no setting
    assert pc["neighbourhood"] == 3 and pc["image_scoring"] == "nn"


def test_stage4_driver_config_equals_the_stage3_checkpoint_config(monkeypatch):
    """Amendment 4 (Option A): run.py builds its config with config.method_config and loads a
    checkpoint only if the stored config is equal, so this equality is what lets stage 4 score
    the frozen stage-3 models without refitting. The two keys made explicit must also behave
    exactly like the defaults PatchCore used when they were absent."""
    import src.methods.patchcore as pcm
    p = load_protocol()
    spec = next(j for j in validation_jobs(p) if j["family"] == "patchcore_r18")
    stage3_cfg = job_config("patchcore_r18", spec["settings"])
    assert config.method_config("patchcore_r18") == stage3_cfg

    class _NoBackbone(torch.nn.Module):  # no weights needed to read the settings
        channels = [128, 256]

        def __init__(self, *a):
            super().__init__()

    monkeypatch.setattr(pcm, "Backbone", _NoBackbone)
    implicit = {k: v for k, v in stage3_cfg.items() if k not in ("neighbourhood", "image_scoring")}
    a = pcm.PatchCore(stage3_cfg, torch.device("cpu"), 0, 256, 4.0)
    b = pcm.PatchCore(implicit, torch.device("cpu"), 0, 256, 4.0)
    assert (a.neighbourhood, a.image_scoring, a.primary) == (b.neighbourhood, b.image_scoring, b.primary) == (3, "nn", "default")


def test_stage3_refuses_a_protocol_generator_mismatch():
    p = load_protocol()
    p["proxy_validation"]["generator_version"] = -1
    with pytest.raises(SystemExit, match="amendment"):
        check_protocol_consistency(p)


def _fake_family_results(root, protocol, gains, noise, categories=("a", "b"), family="padim", proxy="P",
                         protocol_sha="H"):
    """Proxy results for one family with given mean S gains over the baseline."""
    rng = np.random.default_rng(0)
    base = rng.normal(0, 1, 2000)
    for job in validation_jobs(protocol):
        if job["family"] != family:
            continue
        for c in categories:
            d = job_dir(root, family, job["job"], c)
            d.mkdir(parents=True)
            arrays, results = {}, {}
            for cand in job["candidates"]:
                g = gains[cand["name"]]
                samples = 0.8 + g + 0.01 * base + noise * rng.normal(0, 1, 2000)
                arrays.update({f"{cand['variant']}__img_auroc": samples, f"{cand['variant']}__aupro": samples})
                results[cand["variant"]] = {"point": {"img_auroc": 0.8 + g, "aupro": 0.8 + g}}
            np.savez(d / "proxy_bootstrap.npz", **arrays)
            prov = {"protocol_sha256": protocol_sha, "code_sha256": "C"}
            rec = {"results": results, "latency_ms_median": 3.0 + (job["job"] != "baseline"),
                   "config": job_config(family, job["settings"]), "proxy_sha256": proxy,
                   "data": {"generator_version": protocol["proxy_validation"]["generator_version"]},
                   "provenance": prov, "provenance_at_evaluation": prov}
            (d / "proxy_metrics.json").write_text(json.dumps(rec), encoding="utf-8")


def _multi_family_protocol():
    """Synthetic multi-family protocol used to exercise selection logic independently of amendment 3."""
    p = load_protocol()
    p["candidates"] = {
        **p["candidates"],
        "padim": [{"name": "baseline", "settings": {}},
                  {"name": "wrn50_dims100", "settings": {"backbone": "wide_resnet50_2", "n_dims": 100}}],
        "patchcore_r18": {"grid": {"neighbourhood": [3, 5], "coreset_ratio": [0.1], "image_scoring": ["nn", "reweighted"]},
                          "baseline": {"neighbourhood": 3, "coreset_ratio": 0.1, "image_scoring": "nn"}},
        "patchcore_wrn50": {"grid": {"neighbourhood": [3], "coreset_ratio": [0.1], "image_scoring": ["nn", "reweighted"]},
                            "baseline": {"neighbourhood": 3, "coreset_ratio": 0.1, "image_scoring": "nn"}},
        "cae": [{"name": "baseline", "settings": {}}],
    }
    return p


def test_selection_replaces_baseline_only_for_a_clear_proxy_gain(tmp_path):
    from src.selection import select_family
    p = _multi_family_protocol()
    _fake_family_results(tmp_path / "clear", p, {"baseline": 0, "wrn50_dims100": 0.05}, noise=0.002)
    r = select_family(p, "padim", tmp_path / "clear", categories=("a", "b"))
    assert r["selected"] == "wrn50_dims100"
    row = next(x for x in r["candidates"] if x["candidate"] == "wrn50_dims100")
    assert row["diff_vs_baseline"] == pytest.approx(0.05, abs=1e-12)  # exact difference (finding F11)
    _fake_family_results(tmp_path / "noise", p, {"baseline": 0, "wrn50_dims100": 0.003}, noise=0.05)
    r = select_family(p, "padim", tmp_path / "noise", categories=("a", "b"))
    assert r["selected"] == "baseline"  # a small gain inside the noise does not replace the baseline


def test_selection_refuses_incomplete_results(tmp_path):
    from src.selection import select_family
    p = _multi_family_protocol()
    _fake_family_results(tmp_path, p, {"baseline": 0, "wrn50_dims100": 0.05}, noise=0.002, categories=("a",))
    with pytest.raises(FileNotFoundError):
        select_family(p, "padim", tmp_path, categories=("a", "b"))


def test_run_selection_selects_each_complete_family_on_its_own(tmp_path, monkeypatch):
    """Findings F3/F4: missing CAE results do not hold back the other families; stale
    selection files are removed; inputs must share protocol, settings and proxy."""
    from src import selection
    from src.provenance import code_fingerprint
    p, h = _multi_family_protocol(), code_fingerprint()["protocol_sha256"]
    monkeypatch.setattr(selection, "load_protocol", lambda: p)
    (tmp_path / "selection.md").write_text("stale", encoding="utf-8")
    _fake_family_results(tmp_path, p, {"baseline": 0, "wrn50_dims100": 0.05}, 0.002, protocol_sha=h)
    _fake_family_results(tmp_path, p, {"p3_r0.1_nn": 0, "p3_r0.1_reweighted": 0.0, "p5_r0.1_nn": 0.0,
                                       "p5_r0.1_reweighted": 0.0}, 0.002, family="patchcore_r18", protocol_sha=h)
    _fake_family_results(tmp_path, p, {"p3_r0.1_nn": 0, "p3_r0.1_reweighted": 0.0}, 0.002,
                         family="patchcore_wrn50", proxy="OTHER", protocol_sha=h)
    out = selection.run_selection(tmp_path, categories=("a", "b"))
    assert out["families"]["padim"]["selected"] == "wrn50_dims100"
    assert out["families"]["patchcore_r18"]["selected"] == "p3_r0.1_nn"
    assert "another proxy set" in out["not_selected"]["patchcore_wrn50"]
    assert "missing proxy result" in out["not_selected"]["cae"]
    assert out["provenance"]["protocol_sha256"] == h
    md = (tmp_path / "selection.md").read_text(encoding="utf-8")
    assert "stale" not in md and "cae: NOT SELECTED" in md


def test_selection_refuses_results_of_other_settings_or_protocol(tmp_path):
    from src.selection import InconsistentResults, candidate_scores, family_candidates
    p = _multi_family_protocol()
    _fake_family_results(tmp_path, p, {"baseline": 0, "wrn50_dims100": 0.0}, 0.002, protocol_sha="old")
    cand = family_candidates(p, "padim")[0]
    expect = {"generator_version": p["proxy_validation"]["generator_version"], "protocol_sha256": "new"}
    with pytest.raises(InconsistentResults, match="protocol"):
        candidate_scores(tmp_path, "padim", cand, ("a", "b"), expect)
    f = job_dir(tmp_path, "padim", "baseline", "a") / "proxy_metrics.json"
    rec = json.loads(f.read_text(encoding="utf-8"))
    rec["config"]["batch_size"] = 4
    f.write_text(json.dumps(rec), encoding="utf-8")
    with pytest.raises(InconsistentResults, match="settings"):
        candidate_scores(tmp_path, "padim", cand, ("a", "b"), dict(expect, protocol_sha256="old"))


def test_proxy_hash_follows_content(tmp_path, monkeypatch):
    from src import validation
    monkeypatch.setattr(config, "CACHE_DIR", tmp_path)
    d = tmp_path / f"proxy_{config.IMAGE_SIZE}" / "x"
    d.mkdir(parents=True)
    for name in validation.PROXY_FILES:
        (d / name).write_bytes(b"1")
    h1 = validation.proxy_sha256("x")
    (d / "masks.npy").write_bytes(b"2")
    assert validation.proxy_sha256("x") != h1


def test_commit_gate_gives_up_without_starting(monkeypatch):
    import run_validation
    monkeypatch.setattr(run_validation, "GATE_WAIT_S", 0)
    ok, free = run_validation._wait_for_commit(10 ** 9, "test")
    assert not ok and free > 0
    ok, _ = run_validation._wait_for_commit(0, "test")
    assert ok
