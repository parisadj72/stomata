## YOLOv5 Dependency Management

**Decision:** YOLOv5 is included as a Git submodule pointing at [Ultralytics YOLOv5](https://github.com/ultralytics/yolov5), rather than vendoring its source into this repository.

**Reason:**  
This keeps the repository smaller, pins a reproducible YOLOv5 revision, and avoids pulling upstream changes unintentionally.

## Which YOLOv5 version do cloners get?

Cloners always get the commit stored in **stomata-counting**, never `main` or the latest YOLOv5 on the Ultralytics repository, unless a maintainer bumps that pointer in a new commit (see [Updating YOLOv5 (maintainers)](#updating-yolov5-maintainers)).

## Getting `yolov5/` in your clone

From the parent directory:

```bash
git clone --recurse-submodules git@gitlab.science.gc.ca:aafc-lethbridge-carsu/stomata-counting.git
cd stomata-counting
```

If the repository was cloned without submodules:

```bash
cd stomata-counting
git submodule update --init --recursive
```

To add the submodule in a new maintenance branch (maintainers only; skip if `.gitmodules` already defines `yolov5`):

```bash
git submodule add https://github.com/ultralytics/yolov5.git yolov5
git commit -m "Add YOLOv5 submodule"
```

The pipeline expects `yolov5/detect.py` on the path implied by `params.yolo_folder` (default `yolov5`) in `nextflow.config`.

## Why a submodule

- Third-party code stays in its own history instead of a flat copy.
- Updates are an intentional `git pull` inside `yolov5/` plus a commit that bumps the submodule pointer.

## Updating YOLOv5 (maintainers)

```bash
cd yolov5
git fetch
git checkout <tag-or-commit>
cd ..
git add yolov5
git commit -m "Bump YOLOv5 submodule"
```
