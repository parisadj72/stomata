#!/usr/bin/env python
import os
import sys
import cv2
import numpy as np
from pathlib import Path

# ------------------------------------------------
# Setup paths
# ------------------------------------------------

# Nextflow's $img_file becomes sys.argv[1]
img_path = Path(sys.argv[1]) # yolo_output/run/*.jpg file
# Nextflow's $label_file becomes sys.argv[2]
label_path = Path(sys.argv[2]) # yolo_output/run/labels/*.txt file

img_name = Path(img_path).stem

#Box extraction 
def extract_bbox(img_path, label_path):

    img = cv2.imread(img_path)
    if img is None: 
        return []
    h, w, _ = img.shape

    img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)  # convert BGR to RGB

    # Load labels; handle empty files
    if label_path.stat().st_size == 0:
        return []

    # Load labels; handle empty files
    try:
        label = np.loadtxt(label_path).reshape(-1, 5)
    except Exception as e:
        print(f"Warning: Could not read {label_path}: {e}")
        return []


    patches = []

    for idx, bbox in enumerate(label):
        # Convert YOLO normalized to pixel coords
        bbox_center_w = int(bbox[1] * w)
        bbox_center_h = int(bbox[2] * h)
        bbox_w = int(bbox[3] * w)
        bbox_h = int(bbox[4] * h)

        x1 = max(0, bbox_center_w - bbox_w // 2)
        y1 = max(0, bbox_center_h - bbox_h // 2)
        x2 = min(w, bbox_center_w + bbox_w // 2)
        y2 = min(h, bbox_center_h + bbox_h // 2)

        patch = img[y1:y2, x1:x2, :]
        if patch.size > 0:
            patches.append(patch)

    return patches

print("SOURCE_IMAGES exists:", os.path.exists(img_path))
print("BBOX_DIR exists:", os.path.exists(label_path))

patches = extract_bbox(img_path, label_path)

for idx, p in enumerate(patches):
    out_name = f"boundingBoxes/{img_name}_{idx}.png"
    Path("boundingBoxes").mkdir(exist_ok=True)
    img_bgr = cv2.cvtColor(p, cv2.COLOR_RGB2BGR)
    cv2.imwrite(out_name, img_bgr)

print("Bounding box extraction finished.")