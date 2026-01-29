import pydicom
import cv2
import numpy as np
import os

def dicom_to_png(dicom_path, save_path):
    ds = pydicom.dcmread(dicom_path)
    image = ds.pixel_array.astype(np.float32)

    # Normalize
    image = (image - image.min()) / (image.max() - image.min() + 1e-8)
    image = (image * 255).astype(np.uint8)

    image = cv2.resize(image, (256, 256))
    cv2.imwrite(save_path, image)
