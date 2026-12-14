import random
import shutil
from pathlib import Path

# -----------------------------
# CONFIG
# -----------------------------
SRC = "results/Step2_Patches/boundingBoxes"
DST = "data"

TRAIN_RATIO = 0.7
VAL_RATIO = 0.15
TEST_RATIO = 0.15

SEED = 42

# -----------------------------
# SETUP
# -----------------------------
random.seed(SEED)

src_path = Path(SRC)

train_dir = Path(DST) / "train/images"
val_dir   = Path(DST) / "val/images"
test_dir  = Path(DST) / "test/images"

for d in [train_dir, val_dir, test_dir]:
    d.mkdir(parents=True, exist_ok=True)

# -----------------------------
# LOAD IMAGES
# -----------------------------
images = list(src_path.glob("*.png"))

if len(images) == 0:
    raise ValueError("No patches found!")

random.shuffle(images)

# -----------------------------
# SPLIT
# -----------------------------
n = len(images)
train_end = int(n * TRAIN_RATIO)
val_end   = int(n * (TRAIN_RATIO + VAL_RATIO))

train_imgs = images[:train_end]
val_imgs   = images[train_end:val_end]
test_imgs  = images[val_end:]

# -----------------------------
# COPY FILES
# -----------------------------
def copy_files(files, dest):
    for f in files:
        shutil.copy(f, dest / f.name)

copy_files(train_imgs, train_dir)
copy_files(val_imgs, val_dir)
copy_files(test_imgs, test_dir)

# -----------------------------
# SUMMARY
# -----------------------------
print(f"Total: {n}")
print(f"Train: {len(train_imgs)}")
print(f"Val: {len(val_imgs)}")
print(f"Test: {len(test_imgs)}")