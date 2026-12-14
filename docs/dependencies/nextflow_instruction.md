
# Stomata Counting Pipeline — Nextflow quick instructions

This page provides short, copy-paste commands to get the pipeline running either locally (workstation) or on the GPSC cluster (HPC). Use the Local section if you have internet access and want Nextflow to create the Conda envs automatically. Use the GPSC section if you must prepare pre-built environments on a shared filesystem.

Prerequisites (both): Linux, git, conda/mamba (Miniforge recommended), Nextflow **v22+** (install below if needed).

**Install Nextflow** if `nextflow -version` is not available:

```bash
curl -s https://get.nextflow.io | bash
mkdir -p ~/bin && mv nextflow ~/bin/
```

Ensure `~/bin` is on your `PATH` (then open a new shell or `source ~/.bashrc`). Alternative: `conda install -c bioconda -c conda-forge nextflow`.

**Profiles** (see `nextflow.config`): use `-profile local` on a single machine and `-profile standard` on GPSC/SLURM.

Clone the repository (include YOLOv5 submodule):

```bash
git clone --recurse-submodules git@gitlab.science.gc.ca:aafc-lethbridge-carsu/stomata-counting.git
cd stomata-counting
source ~/.bashrc   # ensure conda/mamba and ~/bin are on PATH
```

Helpful cleanup (optional):

```bash
# remove old run state if present
rm -rf work .nextflow* .nextflow.log
```

-----------------
Local (single machine, internet available)
-----------------

Option A — let Nextflow build Conda envs automatically (easiest)

1. Edit `main.nf` and replace absolute conda prefixes with the YAML files so Nextflow can create envs. For each process `conda '/gpfs/..../stomata_env_stepX'` change to `conda 'envs/env_stepX.yml'`.

2. Run Nextflow with `-with-conda`:

```bash
nextflow run main.nf \
	--images "/path/to/images/*.jpg" \
	--outdir results \
	-profile local -with-conda -resume
```

Option B — create envs manually (offline-friendly / reproducible)

```bash
conda env create --file envs/env_step1.yml --name stomata_env_step1
conda env create --file envs/env_step2.yml --name stomata_env_step2
conda env create --file envs/env_step3.yml --name stomata_env_step3
```

Then update `main.nf` so each process `conda` points to the full environment path printed by `conda env list` (or `conda info --base`). Run Nextflow without `-with-conda`:

```bash
nextflow run main.nf --images "/path/to/images/*.jpg" -profile local -resume
```

-----------------
GPSC / HPC (cluster, offline compute nodes)
-----------------

Do all environment creation from the login node (not compute nodes). The pipeline expects environments at specific prefixes — create them with `--prefix`.

```bash
# on login node
conda env create --prefix /gpfs/fs7/aafc/projects/J-003407_aba_drought_tolerance/code/conda/envs/stomata_env_step1 --file envs/env_step1.yml
conda env create --prefix /gpfs/fs7/aafc/projects/J-003407_aba_drought_tolerance/code/conda/envs/stomata_env_step2 --file envs/env_step2.yml
conda env create --prefix /gpfs/fs7/aafc/projects/J-003407_aba_drought_tolerance/code/conda/envs/stomata_env_step3 --file envs/env_step3.yml
```

Before the first `sbatch`, create the log directory (SLURM output paths must exist):

```bash
mkdir -p logs
```

Submit the provided SLURM job script (it is configured to run Nextflow in offline mode):

```bash
sbatch run_pipeline.sh
```

Or run Nextflow yourself from the login node (example with custom images):

```bash
nextflow run main.nf --images "/gpfs/path/to/images/*.jpg" -profile standard -resume
```

Notes for GPSC/HPC:

- `run_pipeline.sh` sources `env.sh` — add module loads or `PATH` changes there if your site requires them.
- `run_pipeline.sh` sets `NXF_OFFLINE=true` and expects prebuilt envs; do NOT use `-with-conda` in SLURM jobs on compute nodes.
- Use `-resume` to reuse `work/` and speed reruns.
- Check `logs/` for job stdout/stderr and `results/` for outputs.

**GPSC end-to-end check** (login node): submodule present → Conda envs at `main.nf` prefixes → weights in `models/` → images match `model_map` → `mkdir -p logs` → `sbatch run_pipeline.sh` → expect `results/Step*` and `results/Step3_Measurements/res.csv`. See [docs/user-guide.md](../user-guide.md) for the full checklist.

-----------------
YOLOv5 submodule
-----------------

YOLOv5 is expected in the `yolov5/` folder. If not present, add it as a submodule so git tracks the correct version:

```bash
git submodule update --init --recursive
# or to add fresh:
git submodule add https://github.com/ultralytics/yolov5.git yolov5
git commit -m "Add YOLOv5 submodule"
```

-----------------
Troubleshooting tips
-----------------

- If Nextflow fails with "Unknown magnification", check that image filenames include the magnification string (e.g. `X400`, `400x`, etc.) matching `params.model_map` in `nextflow.config`.
- If no CSVs are generated, inspect `work/` and `logs/` and re-run with `-resume` after fixing issues.
- Use `nextflow log` and `.nextflow.log` for detailed debugging information.
