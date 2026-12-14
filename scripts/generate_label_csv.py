import os
import random
from pathlib import Path
import pandas as pd
import cv2
import numpy as np

# ----------------------------
# Parameters
# ----------------------------
PATCH_DIR = Path("results/Step2_Patches/boundingBoxes")
OUT_DIR = Path("data")
TRAIN_RATIO = 0.8  # 80% train, 20% val
MAX_PATCHES = 500  # maximum patches to use

# ----------------------------
# Gather patches
# ----------------------------
patch_files = list(PATCH_DIR.glob("*.png"))
random.shuffle(patch_files)

# Limit to MAX_PATCHES
if len(patch_files) > MAX_PATCHES:
    patch_files = patch_files[:MAX_PATCHES]

# Split into train and val
train_cutoff = int(len(patch_files) * TRAIN_RATIO)
train_files = patch_files[:train_cutoff]
val_files = patch_files[train_cutoff:]

# Prepare output folders
for split in ["train", "val"]:
    (OUT_DIR / split / "images").mkdir(parents=True, exist_ok=True)

# ----------------------------
# Function to compute stomata and hole areas
# ----------------------------
def compute_areas(patch_file):
    """
    Computes stomata_area and hole_area for a single patch.
    Assumes stomata are darker than background (grayscale image).
    """
    img = cv2.imread(str(patch_file), cv2.IMREAD_GRAYSCALE)
    h, w = img.shape[:2]

    # Threshold to separate stomata from background
    _, thresh = cv2.threshold(img, 127, 255, cv2.THRESH_BINARY_INV)

    # Stomata area = sum of white pixels in thresholded image
    stomata_area = int(np.sum(thresh > 0))

    # Hole area = remaining pixels
    total_area = h * w
    hole_area = total_area - stomata_area

    return stomata_area, hole_area

# ----------------------------
# Create CSV for train and val
# ----------------------------
for split_name, split_files in zip(["train","val"], [train_files, val_files]):
    rows = []
    for patch_file in split_files:
        # move patch image to proper folder
        out_img_path = OUT_DIR / split_name / "images" / patch_file.name
        os.rename(patch_file, out_img_path)

        # compute true areas
        stomata_area, hole_area = compute_areas(out_img_path)
        rows.append([patch_file.name, stomata_area, hole_area])

    # save CSV
    df = pd.DataFrame(rows, columns=["image_name","stomata_area","hole_area"])
    csv_path = OUT_DIR / split_name / f"{split_name}_labels.csv"
    df.to_csv(csv_path, index=False)
    print(f"Saved {split_name} CSV: {csv_path}")

print(f"Total patches used: {len(patch_files)} (train: {len(train_files)}, val: {len(val_files)})")