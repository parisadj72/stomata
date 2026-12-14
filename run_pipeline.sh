#!/bin/bash
#SBATCH --job-name=stomata_counting
#SBATCH --output=logs/%x_%j.out
#SBATCH --error=logs/%x_%j.err
#SBATCH --partition=standard
#SBATCH --account=aafc_aac
#SBATCH --time=24:00:00
#SBATCH --cpus-per-task=2
#SBATCH --mem=4G

# Load your project environment variables (if needed)
source env.sh

export NXF_OFFLINE=true
export NXF_DISABLE_CHECK_LATEST=true

echo "Job started at $(date)"

# Run Nextflow (NO -with-conda! use prebuilt envs!)
# nextflow run main.nf -profile standard -resume
# nextflow run main.nf --run_step3 true --max_images 10 -process.maxForks 30 -profile standard -resume
nextflow run main.nf --run_step3 true --max_images 1 -profile standard -resume

echo "Nextflow finished at $(date)"

echo "Job ended at $(date)"