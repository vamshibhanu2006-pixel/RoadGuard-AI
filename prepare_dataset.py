from pathlib import Path
import random
import shutil

# --------------------------------------------------
# 1. Find the downloaded pothole dataset
# --------------------------------------------------

downloads = Path.home() / "Downloads"
dataset_root = downloads / "Pothole.Dataset.IVCNZ" / "Pothole Dataset"

if not dataset_root.exists():
    print("Dataset folder not found!")
    print("Expected:")
    print(dataset_root)
    input("Press Enter to exit...")
    raise SystemExit

print("Dataset found:")
print(dataset_root)

# --------------------------------------------------
# 2. Find image + label pairs
# --------------------------------------------------

pairs = []

for image_path in dataset_root.glob("*.jpg"):
    label_path = image_path.with_suffix(".txt")

    if label_path.exists():
        pairs.append((image_path, label_path))

print(f"\nFound {len(pairs)} image-label pairs.")

if len(pairs) == 0:
    print("No image-label pairs found.")
    input("Press Enter to exit...")
    raise SystemExit

# --------------------------------------------------
# 3. Shuffle dataset
# --------------------------------------------------

random.seed(42)
random.shuffle(pairs)

# 80% train, 10% validation, 10% test
train_end = int(len(pairs) * 0.80)
val_end = int(len(pairs) * 0.90)

train_pairs = pairs[:train_end]
val_pairs = pairs[train_end:val_end]
test_pairs = pairs[val_end:]

print(f"Train: {len(train_pairs)}")
print(f"Validation: {len(val_pairs)}")
print(f"Test: {len(test_pairs)}")

# --------------------------------------------------
# 4. Create YOLO folder structure
# --------------------------------------------------

project_root = Path(__file__).parent
dataset_dir = project_root / "dataset"

for split in ["train", "val", "test"]:
    (dataset_dir / "images" / split).mkdir(parents=True, exist_ok=True)
    (dataset_dir / "labels" / split).mkdir(parents=True, exist_ok=True)

# --------------------------------------------------
# 5. Copy files
# --------------------------------------------------

def copy_pairs(pairs, split):
    for image_path, label_path in pairs:
        shutil.copy2(
            image_path,
            dataset_dir / "images" / split / image_path.name
        )

        shutil.copy2(
            label_path,
            dataset_dir / "labels" / split / label_path.name
        )

copy_pairs(train_pairs, "train")
copy_pairs(val_pairs, "val")
copy_pairs(test_pairs, "test")

# --------------------------------------------------
# 6. Create data.yaml
# --------------------------------------------------

yaml_path = dataset_dir / "data.yaml"

yaml_content = f"""path: '{dataset_dir.as_posix()}'
train: images/train
val: images/val
test: images/test

names:
  0: pothole
"""

yaml_path.write_text(yaml_content, encoding="utf-8")

print("\n================================")
print("DATASET PREPARATION COMPLETE!")
print("================================")
print(f"Dataset created at: {dataset_dir}")
print(f"data.yaml: {yaml_path}")

input("\nPress Enter to exit...")