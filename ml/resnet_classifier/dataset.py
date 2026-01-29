import os
from PIL import Image
from torch.utils.data import Dataset


class BinaryImageFolder(Dataset):
    """Generic binary dataset expecting directory structure:
    data_dir/
      train/
        normal/
        abnormal/
      test/
        normal/
        abnormal/
    """

    def __init__(self, data_dir, split='train', transform=None):
        self.transform = transform
        self.images = []
        self.labels = []

        base = os.path.join(data_dir, split)
        normal_dir = os.path.join(base, 'normal')
        abnormal_dir = os.path.join(base, 'abnormal')

        if os.path.isdir(normal_dir):
            for fn in sorted(os.listdir(normal_dir)):
                if fn.lower().endswith(('.png', '.jpg', '.jpeg')):
                    self.images.append(os.path.join(normal_dir, fn))
                    self.labels.append(0)

        if os.path.isdir(abnormal_dir):
            for fn in sorted(os.listdir(abnormal_dir)):
                if fn.lower().endswith(('.png', '.jpg', '.jpeg')):
                    self.images.append(os.path.join(abnormal_dir, fn))
                    self.labels.append(1)

        print(f"{split.upper()} - Normal: {self.labels.count(0)}, Abnormal: {self.labels.count(1)}")

    def __len__(self):
        return len(self.images)

    def __getitem__(self, idx):
        path = self.images[idx]
        label = self.labels[idx]
        try:
            img = Image.open(path).convert('RGB')
        except Exception:
            img = Image.new('RGB', (224, 224), color='black')

        if self.transform:
            img = self.transform(img)

        return img, label
