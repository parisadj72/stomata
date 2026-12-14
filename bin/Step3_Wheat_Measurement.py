#!/usr/bin/env python
import os
import gc
import cv2
import torch
import pandas as pd
import argparse
from pathlib import Path
from detectron2.config import get_cfg
from detectron2 import model_zoo
from detectron2.modeling import build_model
from detectron2.checkpoint import DetectionCheckpointer
from detectron2.data import transforms as T
from detectron2.utils.visualizer import Visualizer, ColorMode
from detectron2.data import MetadataCatalog

def main():
    parser = argparse.ArgumentParser(description="Batch stomata measurement")
    # Change: Accept multiple image paths as a list
    parser.add_argument("--patches", nargs='+', required=True, help="List of patch images")
    parser.add_argument("--model", required=True)
    parser.add_argument("--outdir", default=".")
    parser.add_argument("--batch_size", type=int, default=16)
    args = parser.parse_args()

    # We create one CSV per BATCH to keep the file count manageable for Nextflow,
    # but we will name it after the first patch to ensure uniqueness.
    batch_id = Path(args.patches[0]).stem
    output_csv = os.path.join(args.outdir, f"res_{batch_id}.csv")

    # Build model
    cfg = get_cfg()
    cfg.merge_from_file(model_zoo.get_config_file("COCO-InstanceSegmentation/mask_rcnn_R_50_FPN_3x.yaml"))
    cfg.MODEL.WEIGHTS = args.model
    # Use GPU if available, else CPU
    cfg.MODEL.DEVICE = "cuda" if torch.cuda.is_available() else "cpu"
    cfg.MODEL.ROI_HEADS.SCORE_THRESH_TEST = 0.6
    cfg.MODEL.ROI_HEADS.NUM_CLASSES = 27

    model = build_model(cfg)
    DetectionCheckpointer(model).load(args.model)
    model.eval()

    aug = T.ResizeShortestEdge(
        [cfg.INPUT.MIN_SIZE_TEST, cfg.INPUT.MIN_SIZE_TEST],
        cfg.INPUT.MAX_SIZE_TEST
    )

    def prepare(img_path):
        img = cv2.imread(str(img_path)) # Convert Path to string
        if img is None: 
            return None, None # Return a tuple of Nones
        img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        transformed = aug.get_transform(img_rgb).apply_image(img_rgb)
        return {
            "image": torch.as_tensor(transformed.astype("float32").transpose(2, 0, 1)),
            "height": img.shape[0],
            "width": img.shape[1],
        }, img

    rows = []

    # Batch inference loop
    for i in range(0, len(args.patches), args.batch_size):
        batch_paths = args.patches[i:i + args.batch_size]

        # Prepare inputs
        inputs_data = [prepare(p) for p in batch_paths]

        # Check if d is a tuple and d[0] exists
        valid_inputs = [d[0] for d in inputs_data if d is not None and d[0] is not None]
        valid_orig_imgs = [d[1] for d in inputs_data if d is not None and d[0] is not None]
        
        # Match the paths to the successful inputs
        valid_paths = [p for idx, p in enumerate(batch_paths) if inputs_data[idx] is not None and inputs_data[idx][0] is not None]
        
        if not valid_inputs: continue

        with torch.no_grad():
            outputs = model(valid_inputs)

        for img_path, output, orig_img in zip(valid_paths, outputs, valid_orig_imgs):
            p_path = Path(img_path)
            instances = output["instances"].to("cpu")

            # --- DRAW AND SAVE VISUALIZATION ---
            # Detectron2 expects RGB for the Visualizer
            img_rgb = cv2.cvtColor(orig_img, cv2.COLOR_BGR2RGB)
            
            # Use the MetadataCatalog to get class names if available, 
            # otherwise it just shows class IDs
            v = Visualizer(img_rgb, instance_mode=ColorMode.IMAGE_BW)
            out_viz = v.draw_instance_predictions(instances).get_image()
            
            # Convert back to BGR for cv2.imwrite
            out_img_path = os.path.join(args.outdir, f"{p_path.stem}_output.png")
            cv2.imwrite(out_img_path, cv2.cvtColor(out_viz, cv2.COLOR_RGB2BGR))

            # --- DATA EXTRACTION ---
            if len(instances) == 0: continue

            classes = instances.pred_classes
            masks = instances.pred_masks
            areas = masks.view(masks.shape[0], -1).float().sum(1)

            row = {'File Name': p_path.stem,
                   'Aperture Area (pixel)': 0,
                   'Stomata Area (pixel)': 0}

            num_stomata = 0
            for idx in range(len(classes)):
                if classes[idx].item() == 2: # Class 2 = Stomata
                    num_stomata += 1
                    row['Stomata Area (pixel)'] = areas[idx].item()
                else: # Aperture
                    row['Aperture Area (pixel)'] += areas[idx].item()

            if num_stomata == 1:
                rows.append(row)

        # CRITICAL: Move cleanup INSIDE the batch loop
        del outputs
        del valid_inputs
        del valid_orig_imgs
        if torch.cuda.is_available():
            torch.cuda.empty_cache()
        gc.collect()

    # Save CSV
    if rows:
        pd.DataFrame(rows).to_csv(output_csv, index=False)
    else:
        # Create empty CSV with headers to avoid breaking Nextflow merge
        pd.DataFrame(columns=['File Name', 'Aperture Area (pixel)', 'Stomata Area (pixel)']).to_csv(output_csv, index=False)

if __name__ == "__main__":
    main()