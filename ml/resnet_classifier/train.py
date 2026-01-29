import os
import argparse
import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import DataLoader, WeightedRandomSampler
from torchvision import transforms

from ml.resnet_classifier.dataset import BinaryImageFolder
from ml.resnet_classifier.model import ResNetClassifier
from sklearn.metrics import accuracy_score, roc_auc_score
import numpy as np


class FocalLoss(nn.Module):
    def __init__(self, gamma=2.0, weight=None):
        super().__init__()
        self.gamma = gamma
        self.weight = weight

    def forward(self, input, target):
        ce = nn.functional.cross_entropy(input, target, weight=self.weight, reduction='none')
        pt = torch.exp(-ce)
        loss = ((1 - pt) ** self.gamma) * ce
        return loss.mean()


def mixup_data(x, y, alpha=0.4):
    if alpha <= 0:
        return x, y, None, 1.0
    lam = np.random.beta(alpha, alpha)
    batch_size = x.size()[0]
    index = torch.randperm(batch_size).to(x.device)
    mixed_x = lam * x + (1 - lam) * x[index, :]
    y_a, y_b = y, y[index]
    return mixed_x, y_a, y_b, lam



def train(args):
    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    print(f"Using device: {device}")

    # Transforms
    train_transforms = [transforms.Resize((256, 256)), transforms.CenterCrop(224)]
    if args.augment:
        train_transforms = [transforms.RandomResizedCrop(224, scale=(0.8, 1.0)), transforms.RandomHorizontalFlip(), transforms.RandomRotation(10)]
    train_transforms += [transforms.ToTensor(), transforms.Normalize([0.5, 0.5, 0.5], [0.5, 0.5, 0.5])]
    train_transform = transforms.Compose(train_transforms)

    val_transform = transforms.Compose([transforms.Resize((256, 256)), transforms.CenterCrop(224), transforms.ToTensor(), transforms.Normalize([0.5,0.5,0.5],[0.5,0.5,0.5])])

    train_dataset = BinaryImageFolder(args.data_dir, split='train', transform=train_transform)
    val_dataset = BinaryImageFolder(args.data_dir, split='test' if args.use_test_as_val else 'val', transform=val_transform)

    # Class balancing
    labels = np.array(train_dataset.labels)
    class_counts = np.bincount(labels)
    class_weights = 1.0 / (class_counts + 1e-8)
    samples_weight = class_weights[labels]

    if args.use_sampler:
        sampler = WeightedRandomSampler(weights=samples_weight.tolist(), num_samples=len(samples_weight), replacement=True)
        train_loader = DataLoader(train_dataset, batch_size=args.batch_size, sampler=sampler, num_workers=4)
    else:
        train_loader = DataLoader(train_dataset, batch_size=args.batch_size, shuffle=True, num_workers=4)

    val_loader = DataLoader(val_dataset, batch_size=args.batch_size, shuffle=False, num_workers=2)

    model = ResNetClassifier(arch=args.arch, pretrained=args.pretrained, in_channels=3).to(device)

    # Use class weights in loss
    weight_tensor = torch.tensor(class_weights, dtype=torch.float32).to(device)
    if args.focal:
        criterion = FocalLoss(gamma=2.0, weight=weight_tensor)
    else:
        criterion = nn.CrossEntropyLoss(weight=weight_tensor)

    optimizer = optim.AdamW(model.parameters(), lr=args.lr)
    scheduler = optim.lr_scheduler.CosineAnnealingLR(optimizer, T_max=max(1, args.epochs))

    best_val = 0.0
    os.makedirs(args.checkpoint_dir, exist_ok=True)

    for epoch in range(1, args.epochs + 1):
        model.train()
        running_loss = 0.0
        preds = []
        truths = []

        for x, y in train_loader:
            x = x.to(device)
            y = y.to(device)
            # MixUp
            if args.mixup:
                x, y_a, y_b, lam = mixup_data(x, y, alpha=0.4)
                outputs = model(x)
                loss = lam * criterion(outputs, y_a) + (1 - lam) * criterion(outputs, y_b)
            else:
                outputs = model(x)
                loss = criterion(outputs, y)
            optimizer.zero_grad()
            loss.backward()
            optimizer.step()

            running_loss += loss.item() * x.size(0)
            preds.extend(torch.argmax(outputs, dim=1).cpu().numpy().tolist())
            truths.extend(y.cpu().numpy().tolist())

        train_loss = running_loss / max(1, len(train_loader.dataset))
        train_acc = accuracy_score(truths, preds) if len(truths) > 0 else 0.0

        # Scheduler step
        try:
            scheduler.step()
        except Exception:
            pass

        # Validation
        model.eval()
        v_preds = []
        v_truths = []
        v_probs = []
        with torch.no_grad():
            for x, y in val_loader:
                x = x.to(device)
                y = y.to(device)
                outputs = model(x)
                probs = torch.softmax(outputs, dim=1)[:, 1].cpu().numpy().tolist()
                pred = torch.argmax(outputs, dim=1).cpu().numpy().tolist()
                v_probs.extend(probs)
                v_preds.extend(pred)
                v_truths.extend(y.cpu().numpy().tolist())

        val_acc = accuracy_score(v_truths, v_preds) if len(v_truths) > 0 else 0.0
        try:
            val_auc = roc_auc_score(v_truths, v_probs) if len(set(v_truths)) > 1 else 0.0
        except Exception:
            val_auc = 0.0

        print(f"Epoch {epoch}/{args.epochs} - Train loss: {train_loss:.4f} Train acc: {train_acc:.4f} | Val acc: {val_acc:.4f} Val AUC: {val_auc:.4f}")

        if val_acc > best_val:
            best_val = val_acc
            path = os.path.join(args.checkpoint_dir, f"resnet_best_{args.arch}.pth")
            torch.save(model.state_dict(), path)
            print(f"Saved best model to {path}")

    last_path = os.path.join(args.checkpoint_dir, f"resnet_last_{args.arch}.pth")
    torch.save(model.state_dict(), last_path)
    print(f"Training complete. Last model saved to {last_path}")


def parse_args():
    p = argparse.ArgumentParser()
    p.add_argument('--data-dir', type=str, default='data', help='Root data dir containing train/ and test/ with normal/abnormal')
    p.add_argument('--epochs', type=int, default=10)
    p.add_argument('--batch-size', type=int, default=16)
    p.add_argument('--lr', type=float, default=3e-4)
    p.add_argument('--checkpoint-dir', type=str, default='backend/models')
    p.add_argument('--arch', type=str, default='resnet50')
    p.add_argument('--pretrained', action='store_true')
    p.add_argument('--augment', action='store_true')
    p.add_argument('--use-sampler', action='store_true')
    p.add_argument('--focal', action='store_true', help='Use focal loss')
    p.add_argument('--mixup', action='store_true', help='Use MixUp augmentation during training')
    p.add_argument('--use-test-as-val', action='store_true', help='Use data/test as validation set')
    return p.parse_args()


if __name__ == '__main__':
    args = parse_args()
    train(args)
