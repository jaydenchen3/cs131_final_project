import cv2
import mediapipe as mp
import pandas as pd
import os

# ---------------- CONFIG ----------------
base_folder = r"\images"
output_path = r"annotated_dataset.xlsx"

# ---------------- MEDIAPIPE TASKS API ----------------
from mediapipe.tasks import python
from mediapipe.tasks.python import vision

# ---------------- PATH SETUP ----------------
pose_model_path = r"\scripts\pose_landmarker_full.task"
hand_model_path = r"\scripts\pose_landmarker_full.task"

# ---------------- POSE LANDMARKER ----------------
pose_base_options = python.BaseOptions(model_asset_path=pose_model_path)

pose_options = vision.PoseLandmarkerOptions(
    base_options=pose_base_options,
    running_mode=vision.RunningMode.IMAGE,
    num_poses=1,
    min_pose_detection_confidence=0.3,
    min_tracking_confidence=0.3
)

pose_detector = vision.PoseLandmarker.create_from_options(pose_options)

# ---------------- HAND LANDMARKER ----------------
hand_base_options = python.BaseOptions(model_asset_path=hand_model_path)

hand_options = vision.HandLandmarkerOptions(
    base_options=hand_base_options,
    running_mode=vision.RunningMode.IMAGE,
    num_hands=2,
    min_hand_detection_confidence=0.3,
    min_tracking_confidence=0.3
)

hand_detector = vision.HandLandmarker.create_from_options(hand_options)

# ---------------- DATA STORAGE ----------------
data = []

video_folders = sorted(os.listdir(base_folder))

for video_id in video_folders:

    video_path = os.path.join(base_folder, video_id)

    if not os.path.isdir(video_path):
        continue

    images = sorted(os.listdir(video_path))

    for frame_id, img_name in enumerate(images):

        img_path = os.path.join(video_path, img_name)
        image = cv2.imread(img_path)

        if image is None:
            continue

        rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)

        mp_image = mp.Image(
            image_format=mp.ImageFormat.SRGB,
            data=rgb
        )

        # ---------------- POSE ----------------
        pose_result = pose_detector.detect(mp_image)

        shoulder = elbow = wrist = None

        if pose_result.pose_landmarks:
            landmarks = pose_result.pose_landmarks[0]

            shoulder = landmarks[12]
            elbow = landmarks[14]
            wrist = landmarks[16]

        # ---------------- HANDS ----------------
        hand_result = hand_detector.detect(mp_image)

        hand_lms = [None] * 21

        if hand_result.hand_landmarks and hand_result.handedness:

            for i, hand_landmarks in enumerate(hand_result.hand_landmarks):

                handedness = hand_result.handedness[i][0].category_name

                if handedness == "Right":

                    for j, lm in enumerate(hand_landmarks):
                        hand_lms[j] = lm

        # ---------------- ROW ----------------
        row = {
            "video": video_id,
            "frame": frame_id,
            "image_name": img_name
        }

        # Pose
        if shoulder:
            row.update({
                "shoulder_x": shoulder.x,
                "shoulder_y": shoulder.y,
                "shoulder_z": shoulder.z
            })

        if elbow:
            row.update({
                "elbow_x": elbow.x,
                "elbow_y": elbow.y,
                "elbow_z": elbow.z
            })

        if wrist:
            row.update({
                "wrist_x": wrist.x,
                "wrist_y": wrist.y,
                "wrist_z": wrist.z
            })

        # Hand landmarks
        for i in range(21):
            if hand_lms[i]:
                row[f"hand_{i}_x"] = hand_lms[i].x
                row[f"hand_{i}_y"] = hand_lms[i].y
                row[f"hand_{i}_z"] = hand_lms[i].z
            else:
                row[f"hand_{i}_x"] = None
                row[f"hand_{i}_y"] = None
                row[f"hand_{i}_z"] = None

        data.append(row)

# ---------------- CREATE NEW DATAFRAME ----------------
new_df = pd.DataFrame(data)

# ---------------- APPEND AS NEW COLUMNS ----------------
if os.path.exists(output_path):

    old_df = pd.read_excel(output_path)

    # align row count
    max_len = max(len(old_df), len(new_df))

    old_df = old_df.reindex(range(max_len))
    new_df = new_df.reindex(range(max_len))

    combined_df = pd.concat([old_df, new_df], axis=1)

else:
    combined_df = new_df

# ---------------- SAVE ----------------
combined_df.to_excel(output_path, index=False)

print("Saved / appended dataset as NEW COLUMNS")