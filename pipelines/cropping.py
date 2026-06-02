"""
hand_crop_dataset.py

Crops hand regions from image sequences using MediaPipe Pose and Hand
Landmarker models.

Workflow:
1. Load image frames from each video folder.
2. Detect the right wrist using MediaPipe Pose.
3. Create a search region centered on the wrist location.
4. Run MediaPipe Hand Landmarker within the search region.
5. Crop the largest detected hand bounding box.
6. Apply wrist-based and full-image fallbacks when hand detection fails.
7. Save a cropped output image for every input frame.

This script is intended for preprocessing sign-language or gesture
datasets where the hand is the primary region of interest.

Author: Jayden Chen
Date: 06/02/2026
"""

import os
import cv2
import mediapipe as mp
from tqdm import tqdm

from mediapipe.tasks import python
from mediapipe.tasks.python import vision

# =========================================================
# CONFIG
# =========================================================

INPUT_DIR = r"C:\Users\carro\Documents\2025-2026\Spring Quarter\CS131\Final Project\sorted_from_sheet_hand20"
OUTPUT_DIR = r"C:\Users\carro\Documents\2025-2026\Spring Quarter\CS131\Final Project\sorted_from_sheet_hand20_cropped_new"

HAND_MODEL_PATH = r"C:\Users\carro\Documents\2025-2026\Spring Quarter\CS131\Final Project\scripts\hand_landmarker.task"
POSE_MODEL_PATH = r"C:\Users\carro\Documents\2025-2026\Spring Quarter\CS131\Final Project\scripts\pose_landmarker_full.task"

PADDING = 20

# =========================================================
# MODELS
# =========================================================

hand_detector = vision.HandLandmarker.create_from_options(
    vision.HandLandmarkerOptions(
        base_options=python.BaseOptions(model_asset_path=HAND_MODEL_PATH),
        running_mode=vision.RunningMode.IMAGE,
        num_hands=2,
        min_hand_detection_confidence=0.2,
        min_tracking_confidence=0.2
    )
)

pose_detector = vision.PoseLandmarker.create_from_options(
    vision.PoseLandmarkerOptions(
        base_options=python.BaseOptions(model_asset_path=POSE_MODEL_PATH),
        running_mode=vision.RunningMode.IMAGE,
        num_poses=1,
        min_pose_detection_confidence=0.2,
        min_tracking_confidence=0.2
    )
)

# =========================================================
# MEMORY (IMPORTANT FIX)
# =========================================================
last_wrist = None

# =========================================================
# OUTPUT
# =========================================================

os.makedirs(OUTPUT_DIR, exist_ok=True)

video_folders = sorted(os.listdir(INPUT_DIR))

for video_id in video_folders:

    input_video_path = os.path.join(INPUT_DIR, video_id)

    if not os.path.isdir(input_video_path):
        continue

    output_video_path = os.path.join(OUTPUT_DIR, video_id)
    os.makedirs(output_video_path, exist_ok=True)

    image_files = sorted(os.listdir(input_video_path))

    print(f"\nProcessing: {video_id}")

    for img_name in tqdm(image_files):

        img_path = os.path.join(input_video_path, img_name)
        image = cv2.imread(img_path)

        if image is None:
            continue

        h, w, _ = image.shape
        rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)

        mp_image = mp.Image(
            image_format=mp.ImageFormat.SRGB,
            data=rgb
        )

        # =================================================
        # POSE (OPTIONAL)
        # =================================================
        pose_result = pose_detector.detect(mp_image)

        wx, wy = None, None

        if pose_result.pose_landmarks:
            lm = pose_result.pose_landmarks[0]

            # right wrist
            wrist = lm[16]
            wx, wy = int(wrist.x * w), int(wrist.y * h)

            last_wrist = (wx, wy)

        elif last_wrist is not None:
            wx, wy = last_wrist

        # =================================================
        # CROP BASE IMAGE (DEFAULT FULL FRAME)
        # =================================================
        crop_img = image

        if wx is not None:
            x1 = max(wx - 260, 0)
            y1 = max(wy - 260, 0)
            x2 = min(wx + 260, w)
            y2 = min(wy + 260, h)

            crop_img = image[y1:y2, x1:x2]

        # =================================================
        # HAND DETECTION ON CROPPED IMAGE
        # =================================================
        rgb_crop = cv2.cvtColor(crop_img, cv2.COLOR_BGR2RGB)

        mp_crop = mp.Image(
            image_format=mp.ImageFormat.SRGB,
            data=rgb_crop
        )

        hand_result = hand_detector.detect(mp_crop)

        best_crop = None

        if hand_result.hand_landmarks:

            for hand in hand_result.hand_landmarks:

                wrist = hand[0]

                xs = [int(l.x * crop_img.shape[1]) for l in hand]
                ys = [int(l.y * crop_img.shape[0]) for l in hand]

                x1 = max(min(xs) - PADDING, 0)
                y1 = max(min(ys) - PADDING, 0)
                x2 = min(max(xs) + PADDING, crop_img.shape[1])
                y2 = min(max(ys) + PADDING, crop_img.shape[0])

                area = (x2 - x1) * (y2 - y1)

                if best_crop is None or area > best_crop[0]:
                    best_crop = (area, crop_img[y1:y2, x1:x2])

        # =================================================
        # FALLBACKS (KEY FIX)
        # =================================================

        if best_crop is not None:
            final_crop = best_crop[1]

        else:
            # fallback 1: crop region around wrist
            final_crop = crop_img

            # fallback 2: last resort full image crop
            if final_crop is None or final_crop.size == 0:
                final_crop = image

        # =================================================
        # SAVE (NEVER SKIP)
        # =================================================
        cv2.imwrite(
            os.path.join(output_video_path, img_name),
            final_crop
        )

print("\nDone.")