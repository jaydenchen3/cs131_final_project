"""
========================================================
TensorFlow Dataset Builder from Excel Metadata
========================================================

Description:
------------
This script reads image metadata from an Excel file,
filters approved rows, and copies images into a
TensorFlow-compatible directory structure for
binary image classification.

Expected folder structure after execution:
------------------------------------------------
tf_dataset/
├── 0/
│   ├── image1.jpg
│   ├── image2.jpg
│   └── ...
└── 1/
    ├── image3.jpg
    ├── image4.jpg
    └── ...

Requirements:
-------------
- pandas
- openpyxl
- pathlib

Install dependencies:
---------------------
pip install pandas openpyxl

Expected Excel Columns:
-----------------------
- full_path   : absolute path to image
- reviewed    : 1 if reviewed
- include     : 1 if included in dataset
- label       : binary class label (0 or 1)

Author:
-------
Jayden Chen

Date:
-----
2026-05-10
"""

import pandas as pd
import shutil
from pathlib import Path

# ---------------------------------------------------
# CONFIG
# ---------------------------------------------------

EXCEL_FILE = r"C:\Users\carro\Documents\2025-2026\Spring Quarter\CS131\Final Project\exported_dataset\image_annotation_sheet_video_dataset_1_new.xlsx"

OUTPUT_DIR = Path(r"C:\Users\carro\Documents\2025-2026\Spring Quarter\CS131\Final Project\tf_dataset_new_1_every_sec")

# ---------------------------------------------------
# LOAD EXCEL
# ---------------------------------------------------

df = pd.read_excel(EXCEL_FILE)

# ---------------------------------------------------
# FILTER
# ---------------------------------------------------

# only reviewed + included
filtered_df = df[
    (df["reviewed"] == 1) &
    (df["include"] == 1)
]

print(f"Selected {len(filtered_df)} images")

# ---------------------------------------------------
# COPY FILES
# ---------------------------------------------------

for _, row in filtered_df.iterrows():

    src = Path(row["full_path"])

    label = str(int(row["label"]))

    parent_folder = str(row["parent_folder"])

    dst_dir = OUTPUT_DIR / label
    dst_dir.mkdir(parents=True, exist_ok=True)

    # filename format: parentName_imagename.jpg
    new_filename = f"{parent_folder}_{src.name}"

    dst = dst_dir / new_filename

    try:
        shutil.copy2(src, dst)

    except Exception as e:
        print(f"Failed: {src}")
        print(e)

print("Done.")