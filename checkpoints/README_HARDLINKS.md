# checkpoints/final/ files are hard links (2026-12-20, approved by the user)

The 12 files in `checkpoints/final/patchcore_r18/` are **NTFS hard links** to the frozen originals in
`checkpoints/validation/patchcore_r18/p3_r0.1/`: each pair is two names for one file on disk.

- **Why:** they were byte-identical copies; linking freed 1,226,073,541 bytes.
- **What still works:** every path, command and SHA-256 recorded in `protocol/`, `results_final/` and `reports/`.
- **Do not edit these files in place** (nothing in `src/` does: `atomic_torch_save` writes a new file and renames it,
  which would leave the other name unchanged).
- **Copying the project elsewhere** turns each pair back into two independent files. That is harmless.
- **To undo:** delete `checkpoints/final/patchcore_r18/<category>.pt` and copy the file of the same name from
  `checkpoints/validation/patchcore_r18/p3_r0.1/`. Deleting one name never deletes the other.
- **Verify:** `protocol/stage4_frozen_checkpoints.sha256`, checked against both folders.
