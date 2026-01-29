"""
Preprocessing Pipeline for ResoSpine
Standardizes all MRI images to 256x256 grayscale
"""

import os
import cv2
import numpy as np
from pathlib import Path
from tqdm import tqdm

RAW_DIR = "data/raw"
PROCESSED_DIR = "data/processed"
TARGET_SIZE = (256, 256)

def preprocess_image(img_path, output_path):
    """
    Preprocess a single MRI image
    
    Args:
        img_path: Path to input image
        output_path: Path to save processed image
    """
    try:
        # Read image
        img = cv2.imread(img_path, cv2.IMREAD_GRAYSCALE)
        
        if img is None:
            print(f"⚠️  Could not read: {img_path}")
            return False
        
        # Resize to target size
        img_resized = cv2.resize(img, TARGET_SIZE)
        
        # Normalize (optional - enhances contrast)
        img_normalized = cv2.equalizeHist(img_resized)
        
        # Save processed image
        cv2.imwrite(output_path, img_normalized)
        return True
        
    except Exception as e:
        print(f"✗ Error processing {img_path}: {e}")
        return False

def process_directory(region, label):
    """
    Process all images in a directory
    
    Args:
        region: 'cervical' or 'lumbar'
        label: 'normal' or 'abnormal'
    """
    src_dir = os.path.join(RAW_DIR, region, label)
    dst_dir = os.path.join(PROCESSED_DIR, region, label)
    
    # Create output directory
    os.makedirs(dst_dir, exist_ok=True)
    
    # Get all image files
    image_extensions = ('.png', '.jpg', '.jpeg', '.bmp', '.tiff', '.dcm')
    image_files = [f for f in os.listdir(src_dir) if f.lower().endswith(image_extensions)]
    
    if not image_files:
        print(f"⚠️  No images found in {src_dir}")
        return 0
    
    print(f"\nProcessing {region}/{label}: {len(image_files)} images")
    
    success_count = 0
    for img_name in tqdm(image_files, desc=f"{region}/{label}"):
        src_path = os.path.join(src_dir, img_name)
        
        # Change extension to .png for consistency
        base_name = os.path.splitext(img_name)[0]
        dst_path = os.path.join(dst_dir, f"{base_name}.png")
        
        if preprocess_image(src_path, dst_path):
            success_count += 1
    
    print(f"✓ Processed {success_count}/{len(image_files)} images")
    return success_count

def generate_metadata():
    """Generate metadata CSV for all processed images"""
    import csv
    
    metadata_path = "data/metadata.csv"
    
    with open(metadata_path, 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['filename', 'region', 'label', 'split'])
        
        for region in ['cervical', 'lumbar']:
            for label in ['normal', 'abnormal']:
                proc_dir = os.path.join(PROCESSED_DIR, region, label)
                
                if not os.path.exists(proc_dir):
                    continue
                
                images = [f for f in os.listdir(proc_dir) if f.endswith('.png')]
                
                # Split: 70% train, 15% val, 15% test
                np.random.shuffle(images)
                n_train = int(0.7 * len(images))
                n_val = int(0.15 * len(images))
                
                for i, img in enumerate(images):
                    if i < n_train:
                        split = 'train'
                    elif i < n_train + n_val:
                        split = 'val'
                    else:
                        split = 'test'
                    
                    writer.writerow([img, region, label, split])
    
    print(f"\n✓ Metadata saved to {metadata_path}")

def main():
    print("="*60)
    print("ResoSpine Image Preprocessing Pipeline")
    print("="*60)
    
    # Check if raw data exists
    if not os.path.exists(RAW_DIR):
        print(f"\n✗ Raw data directory not found: {RAW_DIR}")
        print("Please run download_datasets.py first")
        return
    
    total_processed = 0
    
    # Process all combinations
    for region in ['cervical', 'lumbar']:
        for label in ['normal', 'abnormal']:
            count = process_directory(region, label)
            total_processed += count
    
    # Generate metadata
    generate_metadata()
    
    print("\n" + "="*60)
    print(f"✅ Preprocessing Complete!")
    print(f"Total images processed: {total_processed}")
    print("="*60)
    
    print("\n📊 Dataset Summary:")
    for region in ['cervical', 'lumbar']:
        for label in ['normal', 'abnormal']:
            proc_dir = os.path.join(PROCESSED_DIR, region, label)
            count = len([f for f in os.listdir(proc_dir) if f.endswith('.png')]) if os.path.exists(proc_dir) else 0
            print(f"  {region.capitalize()} {label.capitalize()}: {count} images")
    
    print("\nNext steps:")
    print("1. python ml/region_detector/train.py")
    print("2. python ml/cervical_model/train.py")
    print("3. python ml/lumbar_model/train.py")

if __name__ == "__main__":
    main()
