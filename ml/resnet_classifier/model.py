import torch.nn as nn
from torchvision import models


class ResNetClassifier(nn.Module):
    def __init__(self, arch='resnet50', pretrained=True, num_classes=2, in_channels=1):
        super().__init__()
        arch = arch.lower()
        if arch == 'resnet101':
            base = models.resnet101(weights=models.ResNet101_Weights.DEFAULT if pretrained else None)
        elif arch == 'resnet34':
            base = models.resnet34(weights=models.ResNet34_Weights.DEFAULT if pretrained else None)
        elif arch == 'resnet18':
            base = models.resnet18(weights=models.ResNet18_Weights.DEFAULT if pretrained else None)
        else:
            base = models.resnet50(weights=models.ResNet50_Weights.DEFAULT if pretrained else None)

        # adapt first conv for grayscale
        if in_channels != 3:
            base.conv1 = nn.Conv2d(in_channels, 64, kernel_size=7, stride=2, padding=3, bias=False)

        # final layer
        base.fc = nn.Linear(base.fc.in_features, num_classes)

        self.net = base

    def forward(self, x):
        return self.net(x)
