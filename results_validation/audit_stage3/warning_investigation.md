# Investigation of the NumPy "not writable" warning during stage-3 scoring

**Method:** static code inspection only. Nothing was rerun, no model was loaded, and no code was changed.

## The warning

Every `log.txt` under `results_validation/patchcore_r18/p3_r0.1/<category>/` contains this, once per GPU-step process:

```
src\validation.py:188: UserWarning: The given NumPy array is not writable, and PyTorch does not support
non-writable tensors. ... (Triggered internally at ...\tensor_numpy.cpp:219.)
  method.predict_batch(torch.from_numpy(images[i:i + 1]).to(device))
```

## Why the array is not writable

1. `src/synthetic.py:335-339`: `load_proxy` opens the proxy images with `np.load(out / "images.npy", mmap_mode="r")`. This is a **read-only memory map**, chosen deliberately so the proxy images are never decoded into a second full copy and the cached file cannot be modified.
2. `src/validation.py:186`: `images = np.asarray(proxy["images"])`. `np.asarray` on a memmap returns a view of the same read-only buffer, not a copy, so `images.flags.writeable` stays `False`.
3. **Line 188 (warm-up)** and `src/experiment.py:50` (`predict_dataset`, the timed scoring loop) both call `torch.from_numpy(images[s:s+b])`.
   - `torch.from_numpy` shares memory with the NumPy array instead of copying it.
   - PyTorch therefore warns that the CPU tensor wraps read-only memory.
   - PyTorch emits this warning once per process, so it appears at line 188, the first call. The later calls in `predict_dataset` are silent but identical.

## Does inference write to the underlying tensor?

**No.** The chain is `torch.from_numpy(images[i:i+1])` → `.to(device)` with `device = cuda`.

- **`.to("cuda")`:** this allocates a new tensor in GPU memory and copies the data into it. The read-only CPU tensor is used only as the copy source and is then discarded.
- **Everything after that operates on the GPU copy or on newly allocated tensors:**
  - `Backbone.forward` (`src/features.py`) starts with `images_uint8.float() / 255.0 - mean`, which creates new tensors and leaves its input unmodified.
  - `PatchCore._embed` and `PatchCore.predict_batch` (`src/methods/patchcore.py:140-149, 223-236`) use `avg_pool2d`, `interpolate`, `cat`, the nearest-neighbour search and `gaussian_blur`. These all return new tensors.
  - The in-place operations in `patchcore.py` are at lines 47, 57, 84, 102, 104 and 105: `clamp_min_`, `sqrt_`, `add_`, `scatter_`, and `minimum(..., out=)`. They act only on intermediate distance tensors computed inside those functions, never on the input images.
- **The read-only CPU tensor is never the target of a write,** so the "undefined behaviour" the warning describes cannot occur on this path.

## Could it have affected the recorded metrics?

No such effect is plausible, and one aspect can be checked directly:
- **No write, no corruption:** since nothing writes to the read-only buffer, the input values seen by the model are exactly the cached proxy images.
- **The cached proxy files are unchanged:** the proxy content hash recorded at GPU-step time (`validation_inference.json: proxy_sha256`) equals the hash of the files on disk now, for all 12 categories (`provenance_audit.md`). Even a hypothetical write through a memory map opened with `mode="r"` could not reach the file, because the OS maps it read-only and an attempt would fault rather than corrupt it.
- **The saved scores are internally consistent:** image AUROC and AP recomputed from `proxy_scores.npz` match the recorded values in every category. This shows the records agree with each other. It does not prove input integrity by itself; that argument rests on the two points above.

**Conclusion: the warning is harmless in this read-only inference path.**

## Proposed fix (for a future, approved code revision only; not applied)

Any change alters the code fingerprint (`e9f4302c…`), so it belongs in a documented revision, not in this audit.

**Option A (smallest change):** copy each batch into writable memory before wrapping it. In `src/experiment.py:50` and the warm-up loop at `src/validation.py:188`:

```python
batch = np.array(images[s:s + batch_size])          # writable copy of one batch only
out = method.predict_batch(torch.from_numpy(batch).to(device))
```

- **Memory:** this copies only one batch (batch size 1 here: 196 KB per image), so peak memory barely changes.
- **Latency:** `predict_dataset` measures latency, so the copy adds a negligible host memcpy to the recorded per-image time. Note this when comparing latencies across code versions.

**Option B (silences the warning, changes nothing else):** keep the zero-copy path and wrap the call in `warnings.catch_warnings()` with a filter for this specific `UserWarning`. This option is less explicit than A.

**Not recommended:** removing `mmap_mode="r"` in `load_proxy`. That would load every proxy set fully into RAM (up to about 53 MB for 270 images) and give up the protection of the cache against accidental writes.

Either fix should be verified with:
- the existing test suite;
- a one-category check that scores are bitwise unchanged, run only under an approved stage that permits inference.
