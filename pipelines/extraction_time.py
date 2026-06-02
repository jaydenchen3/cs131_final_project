"""
========================================================
Video Frame Extraction Utility (Timestamp-Based)
========================================================

Description:
------------
This script extracts frames from video files using
OpenCV and saves them as JPG images at specified
time intervals (in seconds).

Instead of sampling every N frames, the script
samples one frame every N seconds based on the
video FPS.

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
- Timestamp-based frame extraction
- Configurable extraction interval in seconds
- Automatic folder creation
- Optional overwrite support
- Efficient frame seeking using VideoCapture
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
start_sec  : starting timestamp in seconds
end_sec    : ending timestamp in seconds
every_sec  : save one frame every N seconds

Example:
--------
every_sec = 10
-> extracts one frame every 10 seconds

Author:
-------
Jayden Chen

Credits:
--------
Frame extraction logic adapted from community
OpenCV video processing workflows and customized
for timestamp-based dataset generation.

Date:
-----
2026-05-12
"""

import os
import cv2


def extract_frames_by_time(
    video_path,
    frames_dir,
    overwrite=False,
    start_sec=0,
    end_sec=None,
    every_sec=1
):
    """
    Extract frames from a video every N seconds.

    Parameters
    ----------
    video_path : str
        Path to input video

    frames_dir : str
        Directory where frames will be saved

    overwrite : bool
        Overwrite existing frames if True

    start_sec : float
        Starting timestamp in seconds

    end_sec : float or None
        Ending timestamp in seconds
        If None, process until end of video

    every_sec : float
        Save one frame every N seconds
    """

    video_path = os.path.normpath(video_path)
    frames_dir = os.path.normpath(frames_dir)

    assert os.path.exists(video_path), f"Video not found: {video_path}"

    capture = cv2.VideoCapture(video_path)

    fps = capture.get(cv2.CAP_PROP_FPS)
    total_frames = int(capture.get(cv2.CAP_PROP_FRAME_COUNT))

    duration_sec = total_frames / fps

    if end_sec is None or end_sec > duration_sec:
        end_sec = duration_sec

    # Create base output directory
    os.makedirs(frames_dir, exist_ok=True)

    video_filename = os.path.splitext(os.path.basename(video_path))[0]
    output_folder = os.path.join(frames_dir, video_filename)
    os.makedirs(output_folder, exist_ok=True)

    saved_count = 0
    current_sec = start_sec

    while current_sec <= end_sec:

        # Convert timestamp -> frame index
        frame_number = int(current_sec * fps)

        # Jump directly to frame
        capture.set(cv2.CAP_PROP_POS_FRAMES, frame_number)

        ret, image = capture.read()

        if not ret or image is None:
            print(f"Warning: could not read frame at {current_sec:.2f}s")
            current_sec += every_sec
            continue

        # Convert seconds -> HH-MM-SS format
        hours = int(current_sec // 3600)
        minutes = int((current_sec % 3600) // 60)
        seconds = int(current_sec % 60)

        timestamp_str = f"{hours:02d}-{minutes:02d}-{seconds:02d}"

        save_path = os.path.join(
            output_folder,
            f"{timestamp_str}.jpg"
        )
        if overwrite or not os.path.exists(save_path):
            cv2.imwrite(save_path, image)
            saved_count += 1

        current_sec += every_sec

    capture.release()
    return saved_count


# ========================================================
# Batch process all videos in folder
# ========================================================

folder_path = r"C:\Users\carro\Documents\2025-2026\Spring Quarter\CS131\Final Project\video_dataset_"

for filename in os.listdir(folder_path):

    file_path = os.path.join(folder_path, filename)

    if os.path.isfile(file_path):

        print("Processing:", file_path)

        output_dir = "output_time_dataset_3_every_sec"

        extract_frames_by_time(
            video_path=file_path,
            frames_dir=output_dir,
            overwrite=False,
            start_sec=2.5,   # start extracting at 5 seconds
            every_sec=5   # extract one frame every 10 seconds
        )