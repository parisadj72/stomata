import pandas as pd
from pathlib import Path

# -------------------------------
# CONFIG
# -------------------------------
import sys
IMAGE_DIR = sys.argv[1]
OUTPUT_CSV = sys.argv[2]
MAX_IMAGES = int(sys.argv[3]) if len(sys.argv) > 3 else 0

# Define mapping patterns
MODEL_KEYS = {
    "100x": ["100x", "X100"],
    "200x": ["200x", "X200"],
    "400x": ["400x", "X400"],
}

DEFAULT_MAG = "200x"  # 👈 change this if needed

# -------------------------------
# FUNCTION
# -------------------------------
def detect_magnification(filename):
    name = filename.lower()

    for mag, patterns in MODEL_KEYS.items():
        for p in patterns:
            if p.lower() in name:
                return mag

    print(f"⚠️ No magnification found for {filename}, using default {DEFAULT_MAG}")
    return DEFAULT_MAG


# -------------------------------
# MAIN
# -------------------------------
def main():
    image_dir = Path(IMAGE_DIR)

    if not image_dir.exists():
        raise ValueError(f"Image directory not found: {IMAGE_DIR}")

    rows = []

    all_imgs = sorted(image_dir.rglob("*.jpg"))

    if MAX_IMAGES > 0:
        all_imgs = all_imgs[:MAX_IMAGES]

    for img_path in all_imgs:
        mag = detect_magnification(img_path.name)

        rows.append({
            "image": str(img_path),
            "magnification": mag
        })

    df = pd.DataFrame(rows)

    df.to_csv(OUTPUT_CSV, index=False)

    print(f"✅ Manifest saved to: {OUTPUT_CSV}")
    print(df["magnification"].value_counts())


if __name__ == "__main__":
    main()