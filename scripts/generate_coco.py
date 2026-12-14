import os
import json
import pandas as pd
import cv2

def create_coco_json(image_dir, csv_file, output_json):
    """
    Create a COCO-style JSON from CSV with stomata_area and hole_area per patch.
    """
    df = pd.read_csv(csv_file)

    images = []
    annotations = []
    categories = [{"id": 1, "name": "stomata"}]

    image_id_map = {}
    ann_id = 1
    img_id = 1

    for img_name in df["image_name"].unique():
        img_path = os.path.join(image_dir, img_name)

        if not os.path.exists(img_path):
            print(f"Skipping missing image: {img_name}")
            continue

        img = cv2.imread(img_path)
        h, w = img.shape[:2]

        images.append({
            "id": img_id,
            "file_name": img_name,
            "height": h,
            "width": w
        })

        image_id_map[img_name] = img_id
        img_id += 1

    for _, row in df.iterrows():
        img_name = row["image_name"]

        if img_name not in image_id_map:
            continue

        # Use stomata_area for annotation "area"
        annotation = {
            "id": ann_id,
            "image_id": image_id_map[img_name],
            "category_id": 1,
            "bbox": [0, 0, 0, 0],  # No real bbox; placeholder
            "area": int(row["stomata_area"]),  # actual stomata area
            "segmentation": [],  # no segmentation
            "iscrowd": 0,
            "hole_area": int(row["hole_area"])  # optional extra info
        }

        annotations.append(annotation)
        ann_id += 1

    coco_dict = {
        "images": images,
        "annotations": annotations,
        "categories": categories
    }

    with open(output_json, "w") as f:
        json.dump(coco_dict, f, indent=4)

    print(f"Saved COCO JSON to {output_json}")


# -------------------------------
# USAGE
# -------------------------------
create_coco_json(
    image_dir="data/train/images",
    csv_file="data/train/train_labels.csv",
    output_json="data/train/annotations.json"
)

create_coco_json(
    image_dir="data/val/images",
    csv_file="data/val/val_labels.csv",
    output_json="data/val/annotations.json"
)