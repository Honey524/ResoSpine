"""
Generate Demo/Sample MRI Data for Testing
Creates synthetic grayscale images to test the training pipeline
"""

import os
import cv2
import numpy as np
from tqdm import tqdm

def generate_synthetic_mri(size=(256, 256), seed=None):
    """
    Generate a synthetic MRI-like image
    
    Args:
        size: Image dimensions
        seed: Random seed for reproducibility
    
    Returns:
        Grayscale image array
    """
    if seed is not None:
        np.random.seed(seed)
    
    # Create base image with noise
    img = np.random.normal(128, 30, size).astype(np.uint8)
    
    # Add some structure (circles to simulate vertebrae)
    center_y, center_x = size[0] // 2, size[1] // 2
    
    # Add 3-5 circular structures
    num_structures = np.random.randint(3, 6)
    for i in range(num_structures):
        y_offset = np.random.randint(-80, 80)
        x_offset = np.random.randint(-40, 40)
        radius = np.random.randint(20, 40)
        intensity = np.random.randint(180, 240)
        
        cv2.circle(img, 
                  (center_x + x_offset, center_y + y_offset), 
                  radius, 
                  intensity, 
                  -1)
    
    # Add gaussian blur for realistic look
    img = cv2.GaussianBlur(img, (5, 5), 0)
    
    return img

def generate_abnormal_mri(size=(256, 256), seed=None):
    """
    Generate synthetic abnormal MRI with additional features
    """
    img = generate_synthetic_mri(size, seed)
    
    # Add abnormality markers (bright spots, irregular shapes)
    num_abnormalities = np.random.randint(1, 3)
    
    for i in range(num_abnormalities):
        y = np.random.randint(50, size[0] - 50)
        x = np.random.randint(50, size[1] - 50)
        
        # Add bright lesion or dark degeneration
        if np.random.random() > 0.5:
            cv2.circle(img, (x, y), np.random.randint(10, 25), 250, -1)
        else:
            cv2.circle(img, (x, y), np.random.randint(10, 25), 50, -1)
    
    img = cv2.GaussianBlur(img, (3, 3), 0)
    return img

def create_demo_dataset(num_images_per_class=50):
    """
    Create a complete demo dataset
    
    Args:
        num_images_per_class: Number of images to generate for each class
    """
    print("="*60)
    print("Generating Demo MRI Dataset")
    print("="*60)
    
    categories = [
        ("cervical", "normal"),
        ("cervical", "abnormal"),
        ("lumbar", "normal"),
        ("lumbar", "abnormal"),
    ]
    
    total_images = 0
    
    for region, label in categories:
        output_dir = f"data/raw/{region}/{label}"
        os.makedirs(output_dir, exist_ok=True)
        
        print(f"\nGenerating {region}/{label}...")
        
        for i in tqdm(range(num_images_per_class)):
            # Generate image
            seed = hash(f"{region}_{label}_{i}") % (2**32)
            
            if label == "normal":
                img = generate_synthetic_mri(seed=seed)
            else:
                img = generate_abnormal_mri(seed=seed)
            
            # Save image
            filename = f"{region}_{label}_{i:04d}.png"
            filepath = os.path.join(output_dir, filename)
            cv2.imwrite(filepath, img)
            total_images += 1
    
    print("\n" + "="*60)
    print(f"✅ Demo Dataset Created!")
    print(f"Total images generated: {total_images}")
    print("="*60)
    
    # Summary
    print("\n📊 Dataset Summary:")
    for region, label in categories:
        dir_path = f"data/raw/{region}/{label}"
        count = len([f for f in os.listdir(dir_path) if f.endswith('.png')])
        print(f"  {region.capitalize()} {label.capitalize()}: {count} images")
    
    print("\n✅ Next steps:")
    print("1. python ml/preprocessing/run_preprocessing.py")
    print("2. python ml/region_detector/train_new.py")
    print("3. python ml/cervical_model/train.py")
    print("4. python ml/lumbar_model/train.py")

if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Generate demo MRI dataset")
    parser.add_argument("--num-images", type=int, default=100, 
                       help="Number of images per class (default: 100)")
    args = parser.parse_args()
    
    create_demo_dataset(num_images_per_class=args.num_images)
