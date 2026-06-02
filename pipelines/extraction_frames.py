"""
========================================================
Video Frame Extraction Utility
========================================================

Description:
------------
This script extracts frames from video files using
OpenCV and saves them as JPG images at a specified
frame interval.

Each video gets its own output folder containing
the extracted frames.

Example output structure:
------------------------------------------------
output/
├── video_1/
│   ├── 0000000000.jpg
│   ├── 0000000300.jpg
│   └── ...
├── video_2/
│   ├── 0000000000.jpg
│   └── ...
└── ...

Features:
---------
- Batch processing of multiple videos
- Configurable frame sampling interval
- Automatic folder creation
- Optional overwrite support
- Handles corrupted/missing frames safely

Requirements:
-------------
- opencv-python

Install dependencies:
---------------------
pip install opencv-python

Parameters:
-----------
video_path : path to input video
frames_dir : directory to save extracted frames
overwrite  : overwrite existing frames if True
start      : starting frame index
end        : ending frame index
every      : save every Nth frame

Author:
-------
Jayden Chen

Credits:
--------
Frame extraction logic adapted from community OpenCV
video processing workflows and customized for
batch dataset generation.

Date:
-----
2026-05-10
"""

import os
import cv2

def extract_frames(video_path, frames_dir, overwrite=False, start=-1, end=-1, every=1):
    """
    Extract frames from a video using OpenCV VideoCapture
    """

    video_path = os.path.normpath(video_path)
    frames_dir = os.path.normpath(frames_dir)

    assert os.path.exists(video_path), f"Video not found: {video_path}"

    capture = cv2.VideoCapture(video_path)

    if start < 0:
        start = 0

    if end < 0:
        end = int(capture.get(cv2.CAP_PROP_FRAME_COUNT))

    # IMPORTANT: create output folder
    os.makedirs(frames_dir, exist_ok=True)

    capture.set(cv2.CAP_PROP_POS_FRAMES, start)

    frame = start
    saved_count = 0
    while_safety = 0

    video_filename = os.path.splitext(os.path.basename(video_path))[0]
    output_folder = os.path.join(frames_dir, video_filename)
    os.makedirs(output_folder, exist_ok=True)

    while frame < end:
        ret, image = capture.read()

        if not ret or image is None:
            while_safety += 1
            if while_safety > 500:
                break
            continue

        while_safety = 0

        if (frame - start) % every == 0:
            save_path = os.path.join(output_folder, f"{frame:010d}.jpg")

            if overwrite or not os.path.exists(save_path):
                cv2.imwrite(save_path, image)
                saved_count += 1

        frame += 1

    capture.release()
    return saved_count

folder_path = r"C:\Users\carro\Documents\2025-2026\Spring Quarter\CS131\Final Project\videos"

for filename in os.listdir(folder_path):
    file_path = os.path.join(folder_path, filename)

    if os.path.isfile(file_path):
        print("File:", file_path)
        output_dir = os.path.join("output", os.path.splitext(filename)[0])
        os.makedirs(output_dir, exist_ok=True)
        extract_frames(file_path, output_dir, False, every=300)        