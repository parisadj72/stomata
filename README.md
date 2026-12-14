<!-- omit in toc -->
# STOMATA-COUNTING

[![FR](https://img.shields.io/badge/lang-FR-yellow.svg)](README_FR.md)
[![EN](https://img.shields.io/badge/lang-EN-blue.svg)](README.md)

---

<!-- omit in toc -->
## Table of Contents

- [About](#about)
- [Documentation](#documentation)
- [Credits](#credits)
- [Citation](#citation)
- [Contribution](#contribution)
- [References](#references)
- [Security](#security)
- [License](#license)

---

## About

This repository contains a **Nextflow-based pipeline for automated stomata detection, extraction, and measurement** from wheat microscopy images.

### 🔬 Pipeline steps:
1. **Detection** – YOLO-based stomata detection  
2. **Patch extraction** – bounding box cropping  
3. **Measurement** – morphological analysis using a trained model  

### ✨ Key features:
- Fully reproducible workflow using Nextflow DSL2  
- Designed for **HPC cluster environments (offline compute nodes)**  
- Modular and scalable processing  
- Separation of detection, extraction, and analysis steps  

---

## Documentation

### 🚀 Quick Start

Clone the repository (YOLOv5 is a submodule):

```bash
git clone --recurse-submodules git@gitlab.science.gc.ca:aafc-lethbridge-carsu/stomata-counting.git
cd stomata-counting
```

If you already cloned without submodules: `git submodule update --init --recursive`.

Place trained weights under `models/` (see [docs/user-guide.md](docs/user-guide.md)); they are not shipped in this repository.

### ▶️ Local Quick Start (single machine, internet)

Follow [docs/dependencies/nextflow_instruction.md](docs/dependencies/nextflow_instruction.md): install **Nextflow** if needed, and point each `conda` line in `main.nf` at `envs/env_stepX.yml` instead of GPSC paths. Then use the **`local`** profile.

```bash
nextflow run main.nf --images "/path/to/images/*.jpg" --outdir results -profile local -with-conda -resume
```

### ▶️ Run on HPC / GPSC

Use the **`standard`** profile (SLURM). Create Conda envs at the paths expected by `main.nf`, run `mkdir -p logs`, then submit `run_pipeline.sh`. Details: [docs/dependencies/nextflow_instruction.md](docs/dependencies/nextflow_instruction.md).

#### See the complete user guide for detailed setup, parameters, and outputs:👉 [docs/user-guide.md](docs/user-guide.md)

### 📁 Project structure

```bash
envs/        # Conda environment files
bin/         # Python scripts
main.nf      # Nextflow pipeline
```

---

## Credits

> 👉 *REQUIRED: Acknowledge all contributors and collaborators, and disclose any use of AI-generated content where applicable. If a detailed breakdown of individual contributions is needed, use a [CREDITS.md](CREDITS.md) file to keep the README concise.*

This pipeline was developed as part of a stomata phenotyping workflow.

🤖 Generative AI models were used in the development of this project, and all AI-generated content has been reviewed, verified, and refined by the project team to ensure accuracy.

---

## Citation

To cite this project, click the **`Cite this repository`** button on the right-hand sidebar or refer to the [CITATION.cff](CITATION.cff) file.

---

## Contribution

Contributions are welcome! Please review the guidelines in [CONTRIBUTING.md](CONTRIBUTING.md) and ensure you adhere to our [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md) to foster a respectful and inclusive environment.

---

## References
For a list of key resources used here, see [REFERENCES.md](REFERENCES.md).

---

## Security

⚠️ Do not post any security issues on the public repository! Please report them as described in [SECURITY.md](SECURITY.md).

---

## License

See the [LICENSE](LICENSE) file for details. Visit [LicenseHub](https://licensehub.org) or [tl;drLegal](https://www.tldrlegal.com/) to view a plain-language summary of this license.

**Copyright ©** His Majesty the King in Right of Canada, as represented by the Minister of Agriculture and Agri-Food, 2026.

---
