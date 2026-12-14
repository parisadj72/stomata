#!/usr/bin/env python
import sys
import subprocess

# -------------------------------------------------
# INPUTS
# -------------------------------------------------
img_path = sys.argv[1] # data/sample
yolo_detect_path = sys.argv[2] # yolov5/detect.py"
weights_path = sys.argv[3]  # models/Wheat_detection_400x.pt" or 200 or 100 based on the image

# -------------------------------------------------
# YOLO parameters-----------------------------------
# -------------------------------------------------
IMG_SIZE = 416 #resize images to 416x416 pixels
CONF_THRESHOLD = 0.4 #detection confidence (keep>40%)

# -------------------------------------------------
# RUN YOLO
# -------------------------------------------------
# Tell YOLO to save results in the 'yolo_output' directly inside the current working directory,  
# instead of a nested exp folder. 
# This allows Nextflow to "capture" the results easily.

subprocess.run([
    sys.executable,  # use the Python from the activated conda env
    str(yolo_detect_path),
    "--weights", str(weights_path),
    "--img", str(IMG_SIZE),
    "--conf", str(CONF_THRESHOLD),
    "--iou", "0.3", # added to remove duplicated detections
    "--source", str(img_path),
    "--project", "yolo_output", 
    "--name", "run",
    "--exist-ok",
    "--line-thickness", "1",
    "--save-txt"
], check=True)

# # ===============================
# # Optional: create tarball of results
# # ===============================
# runs_detect_dir = os.path.join(yolov5_dir, "runs", "detect")
# if os.path.exists(runs_detect_dir):
#     subprocess.run([
#         "tar", "-cjvf",
#         os.path.join(project_dir, "res.tar.bz2"),
#         os.path.join(runs_detect_dir, "")
#     ])
