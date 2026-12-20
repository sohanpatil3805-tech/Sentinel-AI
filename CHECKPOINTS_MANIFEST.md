# Model checkpoints

The 12 PatchCore ResNet18 checkpoints (one per VisA category) are **not stored in this repository**:
7 of them exceed GitHub's 100 MiB per-file limit. They are shared separately (Google Drive link in the
README). Put all 12 files in `checkpoints/` with the names below.

These are the frozen models used for the project's official test evaluation. The demo refuses to load
a file whose SHA-256 differs from this list (also in `checkpoints.sha256`).

| File | Size (bytes) | Size (MiB) | Over GitHub's 100 MiB limit | SHA-256 |
|---|---:|---:|:---:|---|
| `candle.pt` | 127,404,407 | 121.5 | yes | `e9a79afc3f6e0a2977efeb49586393c189e17da56a6decef3c4f7ac81e4790ad` |
| `capsules.pt` | 76,757,893 | 73.2 | no | `0e2f02aa4d1a3728ac51a545b8586befc92ef471372b959872d8f17b13fc1bd7` |
| `cashew.pt` | 63,703,415 | 60.8 | no | `fb35942fb8c9650f8423b3adb699b816e5c34b462aa62f367f12a7aba3857fc0` |
| `chewinggum.pt` | 64,174,995 | 61.2 | no | `b5da837e488c5b852b893da9229a26a5537b30df0d49f39a2ac55dbd074a4135` |
| `fryum.pt` | 63,703,408 | 60.8 | no | `8e1c50a2c67101b9ccbcdc70ea7be0c449cd868f4b7b7c718badcdea9cf164f3` |
| `macaroni1.pt` | 127,404,428 | 121.5 | yes | `49a73faeaa56b45b0f73d7df6fa4fe72ea08bace73874d6399f69506545098c7` |
| `macaroni2.pt` | 127,404,428 | 121.5 | yes | `0855c9a4501012eab0f1c02b9766539401985b149bf9ce74d9b72611cf1afa01` |
| `pcb1.pt` | 128,032,617 | 122.1 | yes | `368d2c73cfe5d3fd724e8fd5ac55e22d9c99a1c9d55c94ac8a0a1fa77cb66ae9` |
| `pcb2.pt` | 127,561,065 | 121.7 | yes | `486d7f07e6f1d211d7db2011cc42a766f49da1c83e63b6a92936b753b1d6cc7d` |
| `pcb3.pt` | 128,190,825 | 122.3 | yes | `0b0e735aa0810e327f4828d28d8bc416de4220667ef95d5d94320e85c8fea142` |
| `pcb4.pt` | 128,032,617 | 122.1 | yes | `bc82e6b00d89ef277853724e622d179c52f3d670c86943fee7f675f6779d8e95` |
| `pipe_fryum.pt` | 63,703,443 | 60.8 | no | `221bcf8d71c962908b065f450b0d78875fdc03c76d4573a69cc990f403f5934c` |
| **Total (12 files)** | **1,226,073,541** | **1169.3** | 7 of 12 | |

Files over 50 MiB but under 100 MiB would be accepted by GitHub only with a warning, so all 12 are
distributed the same way.

## Check the downloads

Windows PowerShell, from the repository folder:

```powershell
Get-Content checkpoints.sha256 | ForEach-Object {
  $hash, $file = $_ -split '\s+', 2
  $ok = (Get-FileHash $file -Algorithm SHA256).Hash.ToLower() -eq $hash
  "{0}  {1}" -f ($(if ($ok) {'OK  '} else {'FAIL'}), $file)
}
```

Linux / macOS / Git Bash: `sha256sum -c checkpoints.sha256`

The ImageNet ResNet18 backbone weights (`resnet18-f37072fd.pth`, 46,830,571 bytes) are not included
either: torchvision downloads them automatically the first time a model is loaded.
