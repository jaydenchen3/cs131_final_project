"""
image_annotation_tool.py

Interactive Streamlit application for reviewing, labeling, and exporting
image datasets.

Features:
- Displays images from a dataset one sample at a time.
- Assign binary labels (0 or 1) to each image.
- Mark images for inclusion or exclusion in the final dataset.
- Track review progress across all samples.
- Persist annotations to an Excel spreadsheet.
- Export annotated images into separate folders based on inclusion status.
- Generate an exported spreadsheet containing all annotation metadata.

Inputs:
    ROOT_FOLDER  - Directory containing images to review.
    EXCEL_FILE   - Spreadsheet containing image paths and annotations.

Outputs:
    SAVE_FILE    - Updated annotation spreadsheet.
    EXPORT_FOLDER/
        ├── include_1/
        ├── include_0/
        ├── unlabeled/
        └── dataset_labels.xlsx

Usage:
    streamlit run image_annotation_tool.py

Author: Jayden Chen
Date: 06/02/2026
"""

import streamlit as st
import pandas as pd
from pathlib import Path
from PIL import Image
import shutil

# =========================
# PAGE CONFIG
# =========================
st.set_page_config(
    page_title="Annotation Tool",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# =========================
# STYLE
# =========================
st.markdown("""
<style>

/* spacing */
.block-container {
    padding-top: 2.5rem !important;
    padding-left: 1.5rem;
    padding-right: 1.5rem;
    padding-bottom: 2rem;
}

/* remove streamlit header */
header[data-testid="stHeader"] {
    display: none;
}

/* header card */
.custom-header {
    padding: 16px 18px;
    border-radius: 12px;
    border: 1px solid #e6e6e6;
    background: #f8f9fb;
    margin-top: 12px;
    margin-bottom: 12px;
}

/* title */
.header-title {
    font-size: 18px;
    font-weight: 800;
    margin-bottom: 6px;
}

/* file */
.header-file {
    font-size: 14px;
    margin-bottom: 6px;
    color: #333;
}

/* row */
.header-row {
    display: flex;
    gap: 24px;
    font-size: 14px;
}

/* buttons */
div.stButton > button {
    height: 60px;
    font-size: 16px !important;
    font-weight: 600;
    border-radius: 10px;
}

/* controls */
.control-box {
    padding: 16px;
    border-radius: 10px;
    border: 1px solid #ddd;
    background-color: #fafafa;
}

</style>
""", unsafe_allow_html=True)

# =========================
# CONFIG
# =========================
ROOT_FOLDER = (
    r"C:\Users\carro\Documents\2025-2026"
    r"\Spring Quarter\CS131\Final Project\output_time_dataset_1_every_sec"
)

EXCEL_FILE = r"C:\Users\carro\Documents\2025-2026\Spring Quarter\CS131\Final Project\image_annotation_sheet_video_dataset_1_new.xlsx"

SAVE_FILE = (
    r"C:\Users\carro\Documents\2025-2026"
    r"\Spring Quarter\CS131\Final Project"
    r"\exported_dataset\image_annotation_sheet_video_dataset_1_new.xlsx"
)

EXPORT_FOLDER = (
    r"C:\Users\carro\Documents\2025-2026"
    r"\Spring Quarter\CS131\Final Project\exported_dataset_new"
)

# =========================
# LOAD DATA
# =========================
if "df" not in st.session_state:

    df = pd.read_excel(EXCEL_FILE).copy()

    for col in ["label", "include", "new_label", "reviewed"]:
        if col not in df.columns:
            df[col] = None

    df["label"] = (
        pd.to_numeric(df["label"], errors="coerce")
        .fillna(0)
        .astype(int)
    )

    df["include"] = (
        pd.to_numeric(df["include"], errors="coerce")
        .fillna(0)
        .astype(int)
    )

    df["reviewed"] = (
        df["reviewed"]
        .fillna(False)
        .astype(bool)
    )

    st.session_state.df = df

# =========================
# SESSION STATE
# =========================
if "i" not in st.session_state:
    st.session_state.i = 0

# =========================
# SAVE
# =========================
def save():

    Path(SAVE_FILE).parent.mkdir(
        parents=True,
        exist_ok=True
    )

    st.session_state.df.to_excel(
        SAVE_FILE,
        index=False
    )

# =========================
# LABEL FUNCTIONS
# =========================
def set_label(val):

    i = st.session_state.i
    df = st.session_state.df

    df.at[i, "label"] = int(val)
    df.at[i, "new_label"] = int(val)
    df.at[i, "reviewed"] = True

    st.session_state.df = df
    st.session_state.i = i

    save()

def set_include(val):

    i = st.session_state.i
    df = st.session_state.df

    df.at[i, "include"] = int(val)

    st.session_state.df = df
    st.session_state.i = i

    save()

# =========================
# NAVIGATION
# =========================
def next_image():

    if st.session_state.i < len(st.session_state.df) - 1:
        st.session_state.i += 1

def prev_image():

    if st.session_state.i > 0:
        st.session_state.i -= 1

# =========================
# EXPORT
# =========================
def export_dataset():

    Path(EXPORT_FOLDER).mkdir(
        parents=True,
        exist_ok=True
    )

    inc_dir = Path(EXPORT_FOLDER) / "include_1"
    exc_dir = Path(EXPORT_FOLDER) / "include_0"
    unk_dir = Path(EXPORT_FOLDER) / "unlabeled"

    inc_dir.mkdir(exist_ok=True)
    exc_dir.mkdir(exist_ok=True)
    unk_dir.mkdir(exist_ok=True)

    df = st.session_state.df

    inc = 0
    exc = 0
    unk = 0

    for _, row in df.iterrows():

        img_path = Path(ROOT_FOLDER) / row["relative_path"]

        if not img_path.exists():
            continue

        val = row.get("include", None)

        if val == 1:

            shutil.copy2(
                img_path,
                inc_dir / img_path.name
            )

            inc += 1

        elif val == 0:

            shutil.copy2(
                img_path,
                exc_dir / img_path.name
            )

            exc += 1

        else:

            shutil.copy2(
                img_path,
                unk_dir / img_path.name
            )

            unk += 1

    excel_out = (
        Path(EXPORT_FOLDER)
        / "dataset_labels.xlsx"
    )

    df.to_excel(excel_out, index=False)

    st.success(
        f"Export complete ✔ "
        f"Include:{inc} "
        f"Exclude:{exc} "
        f"Unlabeled:{unk}"
    )

# =========================
# CURRENT DATA
# =========================
df = st.session_state.df
i = st.session_state.i

if i >= len(df):

    st.success("✅ Done!")
    st.stop()

row = df.iloc[i]

img_path = (
    Path(ROOT_FOLDER)
    / row["relative_path"]
)

# =========================
# REFRESH VALUES
# =========================
df = st.session_state.df

current_label = df.at[i, "label"]
current_include = df.at[i, "include"]

# =========================
# HEADER
# =========================
st.markdown(f"""
<div class="custom-header">

<div class="header-title">
🖼 Sample {i+1} / {len(df)}
</div>

<div class="header-file">
📄 File: {row['relative_path']}
</div>

<div class="header-row">
    <div>🏷 <b>Label:</b> {current_label}</div>
    <div>📦 <b>Include:</b> {current_include}</div>
</div>

</div>
""", unsafe_allow_html=True)

st.divider()

# =========================
# MAIN LAYOUT
# =========================
left, right = st.columns([3, 1])

# =========================
# IMAGE
# =========================
with left:

    if img_path.exists():

        image = Image.open(img_path)

        max_h = 650

        w, h = image.size

        if h > max_h:

            scale = max_h / h

            image = image.resize(
                (
                    int(w * scale),
                    int(h * scale)
                )
            )

        st.image(image)

    else:

        st.error("Missing image")

# =========================
# CONTROLS
# =========================
with right:

    st.markdown(
        '<div class="control-box">',
        unsafe_allow_html=True
    )

    st.subheader("Controls")

    # ---------------------
    # LABELS
    # ---------------------
    if st.button(
        "🟢 Label = 1",
        use_container_width=True,
        key="label1"
    ):
        set_label(1)
        st.rerun()

    if st.button(
        "🔴 Label = 0",
        use_container_width=True,
        key="label0"
    ):
        set_label(0)
        st.rerun()

    st.divider()

    # ---------------------
    # INCLUDE
    # ---------------------
    if st.button(
        "✅ Include = 1",
        use_container_width=True,
        key="inc1"
    ):
        set_include(1)
        st.rerun()

    if st.button(
        "❌ Include = 0",
        use_container_width=True,
        key="inc0"
    ):
        set_include(0)
        st.rerun()

    st.divider()

    # ---------------------
    # NAVIGATION
    # ---------------------
    col1, col2 = st.columns(2)

    with col1:

        if st.button(
            "⬅ Prev",
            use_container_width=True
        ):
            prev_image()
            st.rerun()

    with col2:

        if st.button(
            "Next ➡",
            use_container_width=True
        ):
            next_image()
            st.rerun()

    st.divider()

    # ---------------------
    # SAVE
    # ---------------------
    if st.button(
        "💾 Save",
        use_container_width=True
    ):
        save()
        st.success("Saved")

    st.markdown(
        '</div>',
        unsafe_allow_html=True
    )

# =========================
# EXPORT
# =========================
st.divider()

st.subheader("📁 Export Dataset")

if st.button("🚀 Export"):

    export_dataset()

# =========================
# PROGRESS
# =========================
progress = (i + 1) / len(df)

st.progress(progress)

st.caption(f"{i+1} / {len(df)}")