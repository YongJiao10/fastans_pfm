import os
import numpy as np
import nibabel as nib

ROOT_DIR = "/home/yojiao/FASTANS"
PFM_DIR = f"{ROOT_DIR}/PFM"

DLABEL = f"{PFM_DIR}/PFM_Lynch2024priors.dlabel.nii"
LABEL_LIST = f"{ROOT_DIR}/FASTANS/resources/PFM/priors/Lynch2024/Lynch2024_LabelList.txt"

print("\n===== Checking files =====")
print("dlabel exists:", os.path.exists(DLABEL))
print("LabelList exists:", os.path.exists(LABEL_LIST))

# =========================================================
# 1. Load dlabel file and inspect numeric contents
# =========================================================
img = nib.load(DLABEL)
data = img.get_fdata().squeeze()

print("\n===== Basic Data Information =====")
print("Shape:", data.shape)
print("dtype:", data.dtype)

unique = np.unique(data)
print("Unique labels:", unique)
print("Num labels:", len(unique))

print("\n===== Vertex count per numeric label =====")
vals, cnts = unique, np.bincount(data.astype(int))
for v in vals:
    print(f"Label {int(v):2d}: {cnts[int(v)]} vertices")


# =========================================================
# 2. Try reading label table (will fail by design)
# =========================================================
hdr = img.header
axis0 = hdr.get_axis(0)

print("\n===== Checking for label table =====")
if hasattr(axis0, "label"):
    print("axis0.label type:", type(axis0.label))
    if isinstance(axis0.label, dict):
        print("LabelAxis keys:", axis0.label.keys())
        lab = axis0.label.get(0, {})
        print("Label table entries:", len(lab))
        for k, v in lab.items():
            print(k, v)
    else:
        print("⚠ axis0.label exists but is NOT a dict → label table missing")
else:
    print("❌ No label table found in this dlabel file.")


# =========================================================
# 3. Instructions for fixing this file
# =========================================================
print("\n===== How to FIX missing label table =====")
print("Run this command in terminal:")
print(f"""
wb_command -cifti-label-import \\
    {DLABEL} \\
    {LABEL_LIST} \\
    {PFM_DIR}/PFM_Lynch2024priors_fixed.dlabel.nii
""")

print("\n===== Done =====\n")