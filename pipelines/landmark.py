import cv2
import mediapipe as mp
import pandas as pd
import os

# ---------------- CONFIG ----------------
base_folder = "output_time_dataset_2"
output_path = r"C:\Users\carro\Documents\2025-2026\Spring Quarter\CS131\Final Project\image_annotation_sheet_video_dataset_2_wrist.xlsx"

from mediapipe.tasks import python
from mediapipe.tasks.python import vision

# ---------------- MODELS ----------------
pose_model_path = r"C:\Users\carro\Documents\2025-2026\Spring Quarter\CS131\Final Project\scripts\pose_landmarker_full.task"
hand_model_path = r"C:\Users\carro\Documents\2025-2026\Spring Quarter\CS131\Final Project\scripts\hand_landmarker.task"

pose_detector = vision.PoseLandmarker.create_from_options(
    vision.PoseLandmarkerOptions(
        base_options=python.BaseOptions(model_asset_path=pose_model_path),
        running_mode=vision.RunningMode.IMAGE,
        num_poses=1,
        min_pose_detection_confidence=0.3,
        min_tracking_confidence=0.3
    )
)

hand_detector = vision.HandLandmarker.create_from_options(
    vision.HandLandmarkerOptions(
        base_options=python.BaseOptions(model_asset_path=hand_model_path),
        running_mode=vision.RunningMode.IMAGE,
        num_hands=1,
        min_hand_detection_confidence=0.1,
        min_tracking_confidence=0.05
    )
)

# ---------------- HELPERS ----------------
def crop_around_point(image, x, y, margin=220):
    h, w = image.shape[:2]
    x1 = max(0, x - margin)
    y1 = max(0, y - margin)
    x2 = min(w, x + margin)
    y2 = min(h, y + margin)
    return image[y1:y2, x1:x2], x1, y1

# ---------------- DATA ----------------
data = []

video_folders = sorted(os.listdir(base_folder))

for video_id in video_folders:

    video_path = os.path.join(base_folder, video_id)

    if not os.path.isdir(video_path):
        continue

    images = sorted([
        f for f in os.listdir(video_path)
        if f.lower().endswith((".jpg", ".jpeg", ".png"))
    ])

    for frame_id, img_name in enumerate(images):

        img_path = os.path.join(video_path, img_name)
        image = cv2.imread(img_path)

        if image is None:
            continue

        # ---------------- CLAHE ----------------
        lab = cv2.cvtColor(image, cv2.COLOR_BGR2LAB)
        l, a, b = cv2.split(lab)

        clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
        l = clahe.apply(l)

        image = cv2.cvtColor(cv2.merge((l, a, b)), cv2.COLOR_LAB2BGR)

        rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)

        h, w, _ = image.shape

        # ---------------- POSE ----------------
        pose_result = pose_detector.detect(mp_image)

        shoulder = elbow = wrist = None
        crop_offset_x = 0
        crop_offset_y = 0
        hand_image = image

        if pose_result.pose_landmarks:

            lm = pose_result.pose_landmarks[0]

            shoulder = lm[12]
            elbow = lm[14]
            wrist = lm[16]

            sx, sy = int(shoulder.x * w), int(shoulder.y * h)
            ex, ey = int(elbow.x * w), int(elbow.y * h)
            wx, wy = int(wrist.x * w), int(wrist.y * h)

            # draw pose
            cv2.circle(image, (sx, sy), 6, (0,255,0), -1)
            cv2.circle(image, (ex, ey), 6, (255,0,0), -1)
            cv2.circle(image, (wx, wy), 6, (0,0,255), -1)

            cv2.line(image, (sx,sy), (ex,ey), (255,255,0), 2)
            cv2.line(image, (ex,ey), (wx,wy), (255,255,0), 2)

            # ---------------- CROPPING STEP (KEY UPGRADE) ----------------
            hand_image, crop_offset_x, crop_offset_y = crop_around_point(
                image, wx, wy, margin=240
            )

        # ---------------- HAND DETECTION ON CROPPED REGION ----------------
        rgb_hand = cv2.cvtColor(hand_image, cv2.COLOR_BGR2RGB)
        mp_hand = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb_hand)

        hand_result = hand_detector.detect(mp_hand)

        hand_lms = [None] * 21

        if hand_result.hand_landmarks and hand_result.handedness:

            for i, hand_landmarks in enumerate(hand_result.hand_landmarks):

                handedness = hand_result.handedness[i][0].category_name

                if handedness == "Right":

                    hand_lms = hand_landmarks
                    break

        # ---------------- DRAW HAND (OFFSET CORRECTED) ----------------
        if hand_lms[0] is not None:

            for lm in hand_lms:

                cx = int(lm.x * hand_image.shape[1]) + crop_offset_x
                cy = int(lm.y * hand_image.shape[0]) + crop_offset_y

                cv2.circle(image, (cx, cy), 3, (0,255,255), -1)

        # ---------------- DISPLAY ----------------
        scale = 0.6
        cv2.imshow("Landmarks", cv2.resize(image, (0,0), fx=scale, fy=scale))

        if cv2.waitKey(1) == 27:
            cv2.destroyAllWindows()
            exit()

        # ---------------- SAVE ROW ----------------
        row = {
            "video": video_id,
            "frame": frame_id,
            "image_name": img_name
        }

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

        for i in range(21):
            if hand_lms[i] is not None:
                row[f"hand_{i}_x"] = hand_lms[i].x
                row[f"hand_{i}_y"] = hand_lms[i].y
                row[f"hand_{i}_z"] = hand_lms[i].z
            else:
                row[f"hand_{i}_x"] = None
                row[f"hand_{i}_y"] = None
                row[f"hand_{i}_z"] = None

        data.append(row)

# ---------------- SAVE ----------------
cv2.destroyAllWindows()

new_df = pd.DataFrame(data)

if os.path.exists(output_path):
    old_df = pd.read_excel(output_path)

    max_len = max(len(old_df), len(new_df))
    old_df = old_df.reindex(range(max_len))
    new_df = new_df.reindex(range(max_len))

    combined_df = pd.concat([old_df, new_df], axis=1)
else:
    combined_df = new_df

# ---------------- SAVE ----------------
combined_df.to_excel(output_path, index=False)

print("Saved / appended dataset as NEW COLUMNS")