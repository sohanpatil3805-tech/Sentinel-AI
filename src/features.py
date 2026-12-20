"""ImageNet-pretrained ResNet feature extractor, truncated after the deepest
layer a method needs (layer4 and the classifier are dropped)."""
from __future__ import annotations

import torch
import torch.nn as nn
from torchvision import models

CHANNELS = {
    "resnet18": {"layer1": 64, "layer2": 128, "layer3": 256},
    "wide_resnet50_2": {"layer1": 256, "layer2": 512, "layer3": 1024},
}
_ORDER = ("layer1", "layer2", "layer3")
IMAGENET_MEAN = (0.485, 0.456, 0.406)
IMAGENET_STD = (0.229, 0.224, 0.225)


class Backbone(nn.Module):
    def __init__(self, name: str, layers: list[str] | tuple[str, ...]):
        super().__init__()
        if name == "resnet18":
            net = models.resnet18(weights=models.ResNet18_Weights.IMAGENET1K_V1)
        elif name == "wide_resnet50_2":
            net = models.wide_resnet50_2(weights=models.Wide_ResNet50_2_Weights.IMAGENET1K_V1)
        else:
            raise ValueError(f"unknown backbone {name}")
        if any(layer not in _ORDER for layer in layers):
            raise ValueError(f"layers must be among {_ORDER}")
        self.name = name
        self.layers = tuple(layers)
        self.channels = [CHANNELS[name][layer] for layer in self.layers]
        depth = max(_ORDER.index(layer) for layer in self.layers) + 1
        self.stem = nn.Sequential(net.conv1, net.bn1, net.relu, net.maxpool)
        self.blocks = nn.ModuleDict({n: getattr(net, n) for n in _ORDER[:depth]})
        self.register_buffer("mean", torch.tensor(IMAGENET_MEAN).view(1, 3, 1, 1), persistent=False)
        self.register_buffer("std", torch.tensor(IMAGENET_STD).view(1, 3, 1, 1), persistent=False)
        self.eval().requires_grad_(False)

    def forward(self, images_uint8: torch.Tensor) -> dict[str, torch.Tensor]:
        x = (images_uint8.float() / 255.0 - self.mean) / self.std
        x = self.stem(x)
        out = {}
        for name, block in self.blocks.items():
            x = block(x)
            if name in self.layers:
                out[name] = x
        return out

    def num_parameters(self) -> int:
        return sum(p.numel() for p in self.parameters())
