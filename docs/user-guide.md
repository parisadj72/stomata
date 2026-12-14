<!-- omit in toc -->
# STOMATA-COUNTING - USER GUIDE

<!-- omit in toc -->
## Table of Contents

- [Overview](#overview)
  - [Workflow diagram](#workflow-diagram)
- [Data](#data)
- [Installation](#installation)
  - [Pre-requisites](#pre-requisites)
  - [Setup Instructions](#setup-instructions)
- [Parameters](#parameters)
- [Usage](#usage)
- [Output](#output)

---

## Overview

This pipeline performs **automated stomata detection, extraction, and measurement** from wheat microscopy images using a modular Nextflow workflow.

It is designed for **HPC environments where compute nodes do not have internet access**, requiring pre-built environments.

### Workflow diagram

```mermaid
flowchart TD
    A[Input Images] --> B[YOLO Detection]
    B --> C[Bounding Box Labels]
    C --> D[Patch Extraction]
    D --> E[Image Patches]
    E --> F[Measurement Model]
    F --> G[Output Images + CSV Results]
```

---

## Data

### Input data:

- **Images**: RGB microscopy images in .jpg format
- File naming must include magnification (used to select model weights)

Example:

```bash
data/wheat_images/
  Wheat_Scepter_2_8_W_Ad_X400_20210923.jpg
  Wheat_Scepter_3_7_W_Ad_X400_20210923.jpg
```

### Model files:

Detection and measurement weights are **not committed** to the repository (they are large binaries). Obtain or train the following files and place them under `models/`:

- `Wheat_detection_100x.pt`, `Wheat_detection_200x.pt`, `Wheat_detection_400x.pt` (YOLO)
- `Wheat_measurement.pth` (measurement network)

Expected layout:

```bash
models/
  Wheat_detection_100x.pt
  Wheat_detection_200x.pt
  Wheat_detection_400x.pt
  Wheat_measurement.pth
```

Notes:
- Input images must be readable by OpenCV
- Large datasets should be stored on shared HPC storage

---

## Installation

### Pre-requisites

- Linux environment (HPC cluster recommended)
- Conda / Mamba (Miniforge)
- Nextflow v22+ — install at the top of [`nextflow_instruction.md`](dependencies/nextflow_instruction.md)

### Setup Instructions

- Clone the repository:

```bash
git clone --recurse-submodules git@gitlab.science.gc.ca:aafc-lethbridge-carsu/stomata-counting.git
cd stomata-counting
```
- Enable Conda:

```bash
source ~/.bashrc
```

- On GPSC environments has been generated and saved under `projects/J-003407_aba_drought_tolerance/code/conda/envs/`.

  If environments are missing, create them:

  ```bash
  conda env create --file envs/env_step1.yml --name stomata_env_step1
  conda env create --file envs/env_step2.yml --name stomata_env_step2
  conda env create --file envs/env_step3.yml --name stomata_env_step3
  ```

  #### ⚠️ Important

  - Do NOT run environment creation on compute nodes
  - Do NOT use `-with-conda` in Nextflow on HPC when using pre-built env prefixes in `main.nf` (compute nodes are offline)

### YOLOv5 (`yolov5/`)

The pipeline expects Ultralytics YOLOv5 at `yolov5/` (e.g. `yolov5/detect.py`). Clone the **stomata-counting** repo with submodules, or initialize them after the fact:

```bash
git submodule update --init --recursive
```

If you are setting up the submodule manually, see [docs/dependencies/yolov5.md](dependencies/yolov5.md).

---

## Parameters

The pipeline is configured via `params` in [`nextflow.config`](../nextflow.config) or on the command line.

| Parameter        | Description                              | Default |
|-----------------|------------------------------------------|---------|
| `--images`      | Glob or path pattern for input `.jpg` images | `data/wheat_images/*.jpg` |
| `--outdir`      | Published results directory              | `results` |
| `--model_folder`| Directory containing `.pt` / `.pth` weights | `models` |
| `--yolo_folder` | Root of the YOLOv5 checkout            | `yolov5` |

Profiles (see `nextflow.config`):

| Profile     | Use case |
|-------------|----------|
| `standard`  | GPSC / SLURM (`executor = slurm`, shared Conda cache path) |
| `local`     | Single machine (`executor = local`) |

## Model mapping

Magnification tokens in each **filename** are matched to weights via `params.model_map`, for example:

```groovy
model_map = [
    "100x": "Wheat_detection_100x.pt",
    "200x": "Wheat_detection_200x.pt",
    "400x": "Wheat_detection_400x.pt",
    "X100": "Wheat_detection_100x.pt",
    "X200": "Wheat_detection_200x.pt",
    "X400": "Wheat_detection_400x.pt"
]
```

See [`nextflow.config`](../nextflow.config) for the full list.

---

## Usage

This section provides two easy paths to run the pipeline: a simple Local run (single machine, internet available) and the GPSC/HPC run (cluster, offline compute nodes). Follow the one that matches your environment.

**Run locally (recommended for non-experts)**

1. Install **Miniforge/Conda** and **Nextflow (v22+)** on your workstation. Nextflow install commands are at the top of [`docs/dependencies/nextflow_instruction.md`](dependencies/nextflow_instruction.md).

2. Clone the repo (with YOLOv5 submodule) and enter the folder:

    ```bash
    git clone --recurse-submodules git@gitlab.science.gc.ca:aafc-lethbridge-carsu/stomata-counting.git
    cd stomata-counting
    source ~/.bashrc
    ```

3. Two local options:

- Option A — automatic env creation (easy, requires internet):

  - Edit `main.nf` and replace absolute conda env paths (these point to the GPSC shared path) with the packaged YAML files. For example, change lines like:

    ```diff
    - conda '/gpfs/fs7/aafc/projects/J-003407_aba_drought_tolerance/code/conda/envs/stomata_env_step1'
    + conda 'envs/env_step1.yml'
    ```

    Do the same for the Step2 and Step3 `conda` directives.

  - Then run (Nextflow will create the envs using the YAML files):

    ```bash
    nextflow run main.nf \
      --images "/path/to/images/*.jpg" \
      --outdir results \
      -profile local -with-conda -resume
    ```

- Option B — create envs manually (offline-friendly / reproducible):

  ```bash
  conda env create --file envs/env_step1.yml --name stomata_env_step1
  conda env create --file envs/env_step2.yml --name stomata_env_step2
  conda env create --file envs/env_step3.yml --name stomata_env_step3
  ```

  Then update `main.nf` so each `conda` directive points to the full path of the created environment (use `conda info --base` and `conda env list` to find the path).

  Run **without** `-with-conda` (environments already exist):

  ```bash
  nextflow run main.nf \
    --images "/path/to/images/*.jpg" \
    --outdir results \
    -profile local -resume
  ```

**Run on GPSC (HPC cluster)**

Short summary: 1. If no environment found in the project directory, create the three environments on the shared filesystem. 2. Submit Nextflow from the login node. Do not create environments on compute nodes.

1. Log in to the GPSC login node (do not run jobs on compute nodes).

2. Look for three environments under ''. If exist go to Step 3, if not:

    - Create the conda environments in the shared path expected by the pipeline (the pipeline points to these exact prefixes). Use `--prefix` to place them correctly:

      ```bash
      conda env create --prefix /gpfs/fs7/aafc/projects/J-003407_aba_drought_tolerance/code/conda/envs/stomata_env_step1 --file envs/env_step1.yml
      conda env create --prefix /gpfs/fs7/aafc/projects/J-003407_aba_drought_tolerance/code/conda/envs/stomata_env_step2 --file envs/env_step2.yml
      conda env create --prefix /gpfs/fs7/aafc/projects/J-003407_aba_drought_tolerance/code/conda/envs/stomata_env_step3 --file envs/env_step3.yml
      ```

      ⚠️ Follow steps from this link: ["How to create a Conda environment?"](https://001gc.sharepoint.com/sites/94783/SitePages/Miniforge.aspx?web=1)

3. Slurm will generate log directory (SLURM must resolve `#SBATCH --output` / `--error` paths)

4. Submit the pipeline (the repository includes `run_pipeline.sh`):

```bash
sbatch run_pipeline.sh
```

5. Or run Nextflow directly from the login node (pass custom image path as needed):

```bash
nextflow run main.nf --images "/gpfs/path/to/images/*.jpg" -profile standard -resume
```

**GPSC verification checklist (run on the cluster after changes)**

These steps are intended to be executed on a GPSC login node to confirm a reproducible run (adapt paths if your project prefix differs from `main.nf`):

1. `git clone --recurse-submodules …` (or `git submodule update --init --recursive` in an existing clone).
2. If no env found, create Conda envs at the three `--prefix` paths referenced in `main.nf`.
3. `yolov5/detect.py` present; model weights present under `models/`.
4. Sample images whose filenames include a magnification key (e.g. `X400`) matching `params.model_map`.
5. `mkdir -p logs` then `sbatch run_pipeline.sh` (or interactive `nextflow run` with `-profile standard`).
6. Success: `results/Step1_Detections/`, `results/Step2_Patches/`, `results/Step3_Measurements/`, and merged `results/Step3_Measurements/res.csv`.

Notes:

- `run_pipeline.sh` sources `env.sh` (add module loads or site-specific `PATH` there if needed).
- `run_pipeline.sh` sets `NXF_OFFLINE=true` and expects the prebuilt envs; do not use `-with-conda` on compute nodes with this layout.
- Edit `run_pipeline.sh` to pass `--images` or other params to `nextflow run` if defaults are not enough.
- Use `-resume` to reuse `work/` for faster reruns.
- SLURM stdout/stderr: `logs/`; Nextflow trace: `.nextflow.log`.

---

## Output

Directory structure:
```
results/
  Step1_Detections/
  Step2_Patches/
  Step3_Measurements/
```

### Step outputs
Step 1 – Detection

- Annotated images (.jpg)
- YOLO label files (.txt)

Step 2 – Patch extraction

- Cropped bounding box images

Step 3 – Measurement

- Output images with overlays (*_output.png)
- Per-patch CSV files (`res_*.csv`) are merged into `res.csv` in the same folder by the `MERGE_CSVS` process.

Notes

- Intermediate files are stored in work/
- Do NOT delete work/ if you want resumability
- Logs are available in .nextflow.log
---
