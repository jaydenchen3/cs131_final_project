"""
========================================================
Image Dataset Scanner & Annotation Sheet Generator
========================================================

Description:
------------
This script recursively scans a root image directory,
collects metadata for all image files, extracts
timestamps from image filenames, and exports the
results to an Excel spreadsheet for manual annotation.

The generated spreadsheet can be used to:
- assign class labels
- mark valid/invalid images
- track review status
- prepare datasets for TensorFlow/PyTorch pipelines

Expected Filename Format:
-------------------------
HH-MM-SS.jpg

Example:
--------
00-01-30.jpg
-> timestamp = 00:01:30

Example Workflow:
-----------------
1. Extract frames from videos using timestamp naming
2. Run this script
3. Open the generated Excel sheet
4. Fill annotation columns:
      - label
      - include
      - reviewed
      - speed
      - bow
      - style
5. Use the annotated sheet to build ML datasets

Supported Image Formats:
------------------------
- .jpg
- .jpeg
- .png
- .bmp
- .gif
- .tiff
- .webp

Generated Columns:
------------------
filename
stem
extension
timestamp
full_path
relative_path
parent_folder
label
include
reviewed
speed
bow
style

Requirements:
-------------
- pandas
- openpyxl

Install Dependencies:
---------------------
pip install pandas openpyxl

Output:
-------
Creates an Excel file containing image metadata,
timestamps, and empty annotation columns.

Author:
-------
Jayden Chen

Credits:
--------
Built using Python pathlib recursion utilities and
pandas Excel export workflows for computer vision
dataset preparation.

Date:
-----
2026-05-12
"""

from pathlib import Path
import pandas as pd

# ---------------------------------------------------
# CONFIG
# ---------------------------------------------------

# Root image folder
ROOT_FOLDER = r"C:\Users\carro\Documents\2025-2026\Spring Quarter\CS131\Final Project\output_time_dataset_1_every_sec"

# Supported image extensions
IMAGE_EXTENSIONS = {
    ".jpg",
    ".jpeg",
    ".png",
    ".bmp",
    ".gif",
    ".tiff",
    ".webp"
}

# Output Excel file
OUTPUT_FILE = r"C:\Users\carro\Documents\2025-2026\Spring Quarter\CS131\Final Project\image_annotation_sheet_video_dataset_1_new.xlsx"

# ---------------------------------------------------
# SCAN IMAGES
# ---------------------------------------------------

rows = []

root_path = Path(ROOT_FOLDER)

for file_path in root_path.rglob("*"):

    if (
        file_path.is_file()
        and file_path.suffix.lower() in IMAGE_EXTENSIONS
    ):

        stem = file_path.stem

        # Convert:
        # 00-01-30 -> 00:01:30
        timestamp = stem.replace("-", ":")

        rows.append({

            # file metadata
            "filename": file_path.name,
            "stem": stem,
            "extension": file_path.suffix,

            # extracted timestamp
            "timestamp": timestamp,

            # paths
            "full_path": str(file_path.resolve()),
            "relative_path": str(
                file_path.relative_to(root_path)
            ),
            "parent_folder": file_path.parent.name,

            # annotation columns
            "label": "",
            "include": "",
            "reviewed": "",

            # custom metadata columns
            "speed": "",
            "bow": "",
            "style": "",
        })

# ---------------------------------------------------
# EXPORT TO EXCEL
# ---------------------------------------------------

df = pd.DataFrame(rows)

df = df.sort_values(
    by=["parent_folder", "filename"]
)

df.to_excel(OUTPUT_FILE, index=False)

print(
    f"Done. Exported {len(df)} images "
    f"to:\n{OUTPUT_FILE}"
)