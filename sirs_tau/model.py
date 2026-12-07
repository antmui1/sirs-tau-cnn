"""Single-channel ShuffleNet-style CNN with lightness attention."""

import torch
from torch import nn


class LightnessAttention(nn.Module):
    def forward(self, image):
        intensity = image.mean(dim=1, keepdim=True)
        low = intensity.amin(dim=(2, 3), keepdim=True)
        span = intensity.amax(dim=(2, 3), keepdim=True) - low
        weights = (intensity - low) / span.clamp_min(torch.finfo(image.dtype).eps)
        return image * weights


class ShuffleV2Block(nn.Module):
    def __init__(self, in_channels, out_channels, stride):
        super().__init__()
        self.stride = stride
        half = out_channels // 2
        if stride == 2:
            self.branch1 = nn.Sequential(
                nn.Conv2d(
                    in_channels,
                    in_channels,
                    3,
                    stride=2,
                    padding=1,
                    groups=in_channels,
                    bias=False,
                ),
                nn.BatchNorm2d(in_channels),
                nn.Conv2d(in_channels, half, 1, bias=False),
                nn.BatchNorm2d(half),
                nn.ReLU(inplace=True),
            )
        self.branch2 = nn.Sequential(
            nn.Conv2d(in_channels if stride == 2 else half, half, 1, bias=False),
            nn.BatchNorm2d(half),
            nn.ReLU(inplace=True),
            nn.Conv2d(half, half, 3, stride=stride, padding=1, groups=half, bias=False),
            nn.BatchNorm2d(half),
            nn.Conv2d(half, half, 1, bias=False),
            nn.BatchNorm2d(half),
            nn.ReLU(inplace=True),
        )

    def forward(self, x):
        if self.stride == 1:
            left, right = x.chunk(2, dim=1)
            merged = torch.cat((left, self.branch2(right)), dim=1)
        else:
            merged = torch.cat((self.branch1(x), self.branch2(x)), dim=1)
        return torch.channel_shuffle(merged, 2)


def stage(in_channels, out_channels, blocks):
    return nn.Sequential(
        ShuffleV2Block(in_channels, out_channels, 2),
        *(ShuffleV2Block(out_channels, out_channels, 1) for _ in range(blocks - 1)),
    )


class CNN(nn.Module):
    """Preserve the source model's layer names and checkpoint dimensions."""

    def __init__(self):
        super().__init__()
        self.attention = LightnessAttention()
        self.conv1 = nn.Sequential(
            nn.Conv2d(1, 24, 3, stride=2, padding=1, bias=False),
            nn.BatchNorm2d(24),
            nn.ReLU(inplace=True),
        )
        self.maxpool = nn.MaxPool2d(3, stride=2, padding=1)
        self.stage2 = stage(24, 116, 4)
        self.stage3 = stage(116, 232, 8)
        self.stage4 = stage(232, 464, 4)
        self.conv5 = nn.Sequential(
            nn.Conv2d(464, 1024, 1, bias=False),
            nn.BatchNorm2d(1024),
            nn.ReLU(inplace=True),
        )
        self.globalpool = nn.AdaptiveAvgPool2d(1)
        self.fc = nn.Linear(1024, 2)
        for module in self.modules():
            if isinstance(module, nn.Conv2d):
                nn.init.kaiming_normal_(
                    module.weight, mode="fan_out", nonlinearity="relu"
                )
            elif isinstance(module, nn.BatchNorm2d):
                nn.init.ones_(module.weight)
                nn.init.zeros_(module.bias)
            elif isinstance(module, nn.Linear):
                nn.init.normal_(module.weight, std=0.01)
                nn.init.zeros_(module.bias)

    def features(self, images):
        x = self.maxpool(self.conv1(self.attention(images)))
        return self.conv5(self.stage4(self.stage3(self.stage2(x))))

    def classify(self, features):
        return self.fc(self.globalpool(features).flatten(1))

    def forward(self, images):
        return self.classify(self.features(images))
