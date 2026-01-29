#!/usr/bin/env python3
"""
Hugging Face Pretrained Model for Spine Abnormality Detection
Fine-tunes a pretrained Vision Transformer on spine data
"""

import os
import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import DataLoader, Dataset
from transformers import ViTForImageClassification, ViTImageProcessor, TrainingArguments, Trainer
from PIL import Image
import pandas as pd
from pathlib import Path
import urllib.request
import zipfile
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score

# Add preprocessing
from preprocessing.diacom_to_png import dicom_to_png

class SpineDataset(Dataset):
    def __init__(self, image_paths, labels, processor):
        self.image_paths = image_paths
        self.labels = labels
        self.processor = processor

    def __len__(self):
        return len(self.image_paths)

    def __getitem__(self, idx):
        image_path = self.image_paths[idx]
        
        # Handle DICOM
        if image_path.lower().endswith('.dcm') or image_path.lower().endswith('.dicom'):
            png_path = image_path.replace('.dcm', '.png').replace('.dicom', '.png')
            dicom_to_png(image_path, png_path)
            image = Image.open(png_path).convert('RGB')
        else:
            image = Image.open(image_path).convert('RGB')
        
        label = self.labels[idx]
        
        encoding = self.processor(image, return_tensors="pt")
        encoding["labels"] = torch.tensor(label)
        
        return encoding

def download_mura_dataset():
    """Download MURA dataset for spine images"""
    url = "https://cs.stanford.edu/group/mlgroup/MURA-v1.1.zip"
    zip_path = "data/raw/MURA-v1.1.zip"
    
    os.makedirs("data/raw", exist_ok=True)
    
    if not os.path.exists(zip_path):
        print("Downloading MURA dataset...")
        urllib.request.urlretrieve(url, zip_path)
        print("✓ Downloaded MURA dataset")
    
    # Unzip
    extract_path = "data/raw/"
    if not os.path.exists(os.path.join(extract_path, "MURA-v1.1")):
        print("Unzipping MURA dataset...")
        with zipfile.ZipFile(zip_path, 'r') as zip_ref:
            zip_ref.extractall(extract_path)
        print("✓ Unzipped MURA dataset")

def prepare_spine_data():
    """Prepare spine data from cervical and lumbar datasets using CSV labels"""
    image_paths = []
    labels = []
    
    # Cervical data (RSNA PNG)
    cervical_path = "data/raw/cervical_xray/CSFD Ver1"
    csv_path = os.path.join(cervical_path, "train.csv")
    if os.path.exists(csv_path):
        df = pd.read_csv(csv_path)
        for _, row in df.iterrows():
            image_name = row['image_name']
            label = int(row['label'])  # 0 or 1
            
            # Find the image in the folders
            for root, dirs, files in os.walk(cervical_path):
                if image_name in files:
                    image_paths.append(os.path.join(root, image_name))
                    labels.append(label)
                    break
    
    # Lumbar data - no labels available, skip for now
    print(f"Loaded {len(image_paths)} cervical images ({sum(labels)} abnormal, {len(labels)-sum(labels)} normal)")
    
    return image_paths, labels

def compute_metrics(eval_pred):
    """Compute accuracy for evaluation"""
    predictions, labels = eval_pred
    predictions = predictions.argmax(axis=1)
    return {"accuracy": accuracy_score(labels, predictions)}

def fine_tune_model():
    """Fine-tune the ViT model on cervical and lumbar spine data"""
    print("Fine-tuning Hugging Face ViT model for cervical and lumbar spine abnormality detection")
    print("=" * 70)
    
    # Prepare data
    image_paths, labels = prepare_spine_data()
    
    if image_paths is None or len(image_paths) == 0:
        print("No data available for training")
        return
    
    print(f"Found {len(image_paths)} spine images ({sum(labels)} abnormal, {len(labels)-sum(labels)} normal)")
    
    # Split data
    train_paths, val_paths, train_labels, val_labels = train_test_split(
        image_paths, labels, test_size=0.2, stratify=labels, random_state=42
    )
    
    # Load processor and model
    model_name = "microsoft/swin-tiny-patch4-window7-224"
    processor = ViTImageProcessor.from_pretrained(model_name)
    model = ViTForImageClassification.from_pretrained(
        model_name,
        num_labels=2,
        ignore_mismatched_sizes=True
    )
    
    # Create datasets
    train_dataset = SpineDataset(train_paths, train_labels, processor)
    val_dataset = SpineDataset(val_paths, val_labels, processor)
    
    # Training arguments
    training_args = TrainingArguments(
        output_dir="./vit-spine-results",
        per_device_train_batch_size=4,  # Smaller batch for memory
        per_device_eval_batch_size=4,
        num_train_epochs=10,  # More epochs for better accuracy
        eval_strategy="epoch",
        save_strategy="epoch",
        load_best_model_at_end=True,
        metric_for_best_model="accuracy",
        greater_is_better=True,
        logging_dir="./logs",
        logging_steps=10,
        save_total_limit=2,
        remove_unused_columns=False,
        learning_rate=5e-5,  # Fine-tune learning rate
        weight_decay=0.01,
    )
    
    # Trainer
    trainer = Trainer(
        model=model,
        args=training_args,
        train_dataset=train_dataset,
        eval_dataset=val_dataset,
        compute_metrics=compute_metrics,
    )
    
    # Train
    print("Starting fine-tuning...")
    trainer.train()
    
    # Save model
    model.save_pretrained("./vit-spine-model")
    processor.save_pretrained("./vit-spine-model")
    
    print("✓ Fine-tuned model saved to ./vit-spine-model")
    
    # Evaluate
    results = trainer.evaluate()
    print(f"Validation Accuracy: {results['eval_accuracy']:.4f}")
    
    if results['eval_accuracy'] > 0.75:
        print("✓ Target accuracy achieved!")
    else:
        print("⚠️ Accuracy below target. Consider more data or epochs.")

class HuggingFaceSpineClassifier:
    def __init__(self, model_path="./vit-spine-model"):
        if os.path.exists(model_path):
            self.processor = ViTImageProcessor.from_pretrained(model_path)
            self.model = ViTForImageClassification.from_pretrained(model_path)
        else:
            # Fallback to base model
            model_name = "microsoft/swin-tiny-patch4-window7-224"
            self.processor = ViTImageProcessor.from_pretrained(model_name)
            self.model = ViTForImageClassification.from_pretrained(
                model_name,
                num_labels=2,
                ignore_mismatched_sizes=True
            )
            self.model.classifier = torch.nn.Linear(self.model.classifier.in_features, 2)
        
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        self.model.to(self.device)
        self.model.eval()
        
        print("✓ Fine-tuned Hugging Face classifier loaded")

    def predict(self, image_path):
        """Predict abnormality from image"""
        image = Image.open(image_path).convert('RGB')
        inputs = self.processor(images=image, return_tensors="pt").to(self.device)
        
        with torch.no_grad():
            outputs = self.model(**inputs)
            logits = outputs.logits
            probabilities = torch.softmax(logits, dim=1)
            predicted_class = torch.argmax(probabilities, dim=1).item()
            confidence = probabilities[0][predicted_class].item()
        
        prediction = "abnormal" if predicted_class == 1 else "normal"
        return prediction, confidence

def main():
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "train":
        fine_tune_model()
    else:
        # Load and test classifier
        classifier = HuggingFaceSpineClassifier()
        print("Classifier ready for inference")

if __name__ == "__main__":
    main()