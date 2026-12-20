import torch

print("PyTorch version:", torch.__version__)
print("CUDA available:", torch.cuda.is_available())

if torch.cuda.is_available():
    print("GPU:", torch.cuda.get_device_name(0))
    print("VRAM:", round(
        torch.cuda.get_device_properties(0).total_memory / 1024**3, 2
    ), "GB")

    x = torch.rand(1000, 1000, device="cuda")
    print("GPU test successful:", x.device)
else:
    print("CUDA is not available. Check NVIDIA drivers.")