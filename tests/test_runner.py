import json
import time

import numpy as np
import torch

import run
from src.evaluate import thresholds_from_heldout
from src.experiment import record_failure
from src.monitor import MemorySampler, is_memory_error, system_memory, write_failure


def test_memory_errors_are_recognised():
    assert is_memory_error(torch.OutOfMemoryError("CUDA out of memory. Tried to allocate 2.00 GiB"))
    assert is_memory_error(MemoryError())
    assert is_memory_error(RuntimeError("DefaultCPUAllocator: not enough memory: you tried to allocate 8 GB"))
    assert is_memory_error(OSError("[WinError 1455] The paging file is too small for this operation to complete"))
    assert not is_memory_error(ValueError("shapes do not match"))


def test_memory_failure_is_recorded_and_blocks_an_identical_rerun(tmp_path):
    cfg = {"kind": "cae", "batch_size": 16}
    out = tmp_path / "cae" / "pcb3"
    try:
        raise torch.OutOfMemoryError("CUDA out of memory. Tried to allocate 2.00 GiB")
    except torch.OutOfMemoryError as exc:
        record_failure(out, "cae", "pcb3", cfg, "fit", exc)
    saved = json.loads((out / "error.json").read_text(encoding="utf-8"))
    assert saved["kind"] == "memory" and saved["phase"] == "fit"
    assert "Tried to allocate" in saved["message"] and "OutOfMemoryError" in saved["traceback"]
    assert saved["ram"]["system_commit_limit_mb"] > 0
    assert run._blocking_failure(tmp_path, "cae", "pcb3", cfg) is not None
    assert run._blocking_failure(tmp_path, "cae", "pcb3", {**cfg, "batch_size": 8}) is None  # settings changed


def test_other_errors_do_not_block_reruns(tmp_path):
    cfg = {"kind": "padim"}
    try:
        raise ValueError("a bug, fixed in code rather than settings")
    except ValueError as exc:
        write_failure(tmp_path / "padim" / "pcb3", "padim", "pcb3", cfg, "fit", exc)
    assert run._blocking_failure(tmp_path, "padim", "pcb3", cfg) is None


def test_gpu_part_is_redone_when_settings_change(tmp_path):
    d = tmp_path / "padim" / "pcb3"
    d.mkdir(parents=True)
    (d / "inference.json").write_text(json.dumps({"config": {"batch_size": 16}}), encoding="utf-8")
    assert run._gpu_part_done(tmp_path, "padim", "pcb3", {"batch_size": 16})
    assert not run._gpu_part_done(tmp_path, "padim", "pcb3", {"batch_size": 8})


def test_thresholds_use_only_heldout_scores():
    t = thresholds_from_heldout(np.arange(101.0), np.arange(101.0) * 2, 0.99)
    assert t == {"image": 99.0, "pixel": 198.0}


def test_memory_sampler_reports_process_and_system():
    s = system_memory()
    assert 0 < s["available"] <= s["total"] and 0 < s["commit_total"] <= s["commit_limit"]
    with MemorySampler(interval=0.01) as m:
        block = bytearray(64 * 2**20)  # 64 MB, touched
        block[::4096] = b"x" * len(block[::4096])
        time.sleep(0.05)
    out = m.summary()
    assert out["ram_peak_mb"] > 64 and out["commit_peak_mb"] > 64
    assert out["system_commit_available_min_mb"] > 0


def test_trial_commit_failures_count_as_memory():
    from src.monitor import LOW_COMMIT_BYTES, failure_kind, is_memory_message
    # Messages of the first trial attempt's pcb3 failures (error_previous.json)
    assert is_memory_error(RuntimeError("CUDA error: CUBLAS_STATUS_NOT_SUPPORTED when calling `cublasGemmEx( handle, ...)`"))
    assert is_memory_error(RuntimeError("CUDA error: unknown error\nSearch for `cudaErrorUnknown' in ..."))
    assert is_memory_message("OSError: [WinError 1455] The paging file is too small for this operation")
    assert failure_kind(False, LOW_COMMIT_BYTES - 1) == "memory"  # low free commit at failure time
    assert failure_kind(False, 4 * LOW_COMMIT_BYTES) == "error"


def test_driver_records_a_step_failure_the_step_did_not_record(tmp_path):
    cfg = {"kind": "cae", "batch_size": 8}
    tail = ["Traceback (most recent call last):\n",
            "OSError: [WinError 1455] The paging file is too small for this operation to complete.\n"]
    started = time.time() - 1
    rec = run._record_unrecorded_failure(tmp_path, "cae", "pcb3", cfg, "job", 1, tail, started)
    assert rec["kind"] == "memory" and rec["recorded_by"] == "driver" and "1455" in rec["message"]
    assert run._blocking_failure(tmp_path, "cae", "pcb3", cfg) is not None
    # A fresh error.json written by the step itself is kept, not replaced.
    assert run._record_unrecorded_failure(tmp_path, "cae", "pcb3", cfg, "job", 1, ["x\n"], started) is None


def test_metric_step_refuses_an_out_of_date_cache(tmp_path, monkeypatch):
    import pytest
    from src import config, evaluate
    from src.data import CACHE_VERSION, cache_path
    monkeypatch.setattr(config, "CACHE_DIR", tmp_path)
    d = cache_path(tmp_path, "pcb3", config.IMAGE_SIZE)
    d.mkdir(parents=True)
    np.save(d / "masks.npy", np.zeros((1, 4, 4), np.uint8))
    meta = {"version": CACHE_VERSION, "size": config.IMAGE_SIZE, "records": [{"image": "a.jpg", "split": "test"}]}
    (d / "meta.json").write_text(json.dumps(meta), encoding="utf-8")
    assert evaluate.load_test_masks("pcb3")[0] == ["a.jpg"]
    (d / "meta.json").write_text(json.dumps({**meta, "version": CACHE_VERSION - 1}), encoding="utf-8")
    with pytest.raises(RuntimeError, match="out of date"):
        evaluate.load_test_masks("pcb3")
