import cv2 as cv
import mediapipe as mp
import numpy as np
from mediapipe.tasks import python
from mediapipe.tasks.python import vision

from gestures import classify_gesture

from pathlib import Path
import time
import json
import os

current_dir=Path.cwd()

with open(current_dir/'config'/'config.json', "r", encoding="utf-8") as file:
    grab_json = json.load(file)


options=vision.HandLandmarkerOptions(
    base_options=python.BaseOptions(model_asset_path=str(current_dir/'config'/'hand_landmarker.task')),  #loads the .task file which already has the trained hand detector model in it
    running_mode=vision.RunningMode.VIDEO,
    num_hands=1
)

detector=vision.HandLandmarker.create_from_options(options)

capture=cv.VideoCapture(grab_json['camera'])

while True:
    ok, frame = capture.read()
    if not ok:
        break

    frame = cv.flip(frame, 1)
    rgb_frame = cv.cvtColor(frame, cv.COLOR_BGR2RGB)
    mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb_frame)

    timestamp_ms = int(time.monotonic() * 1000)
    result = detector.detect_for_video(mp_image, timestamp_ms)

    if result.hand_landmarks:
        landmarks = result.hand_landmarks[0]
        height, width, _ = frame.shape

        for idx, lm in enumerate(landmarks): # has the point number(idx) and the actual point coordinate(lm) 
            cx = int(lm.x * width) #lm.x and y are percentages of where you are in the screen so multiply by width to obtain actual coordinate
            cy = int(lm.y * height)
            cv.circle(frame, (cx, cy), 5, (0, 255, 0), -1)
            cv.putText(frame, str(idx), (cx + 5, cy - 5), cv.FONT_HERSHEY_SIMPLEX, 0.4, (255, 255, 255), 1)

    gesture_name = ""

    if result.hand_landmarks and result.handedness:
        landmarks = result.hand_landmarks[0]
        detected = classify_gesture(landmarks)
        if detected is not None:
            gesture_name = detected

        height, width, _ = frame.shape
        for idx, lm in enumerate(landmarks):
            cx = int(lm.x * width)
            cy = int(lm.y * height)
            cv.circle(frame, (cx, cy), 5, (0, 255, 0), -1)

    cv.putText(frame, f"Gesture: {gesture_name}", (15, 40), cv.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)

    cv.imshow("Step 1 - Hand Landmarks", frame)
    if cv.waitKey(1) & 0xFF == ord("d"):
        break

capture.release()
cv.destroyAllWindows()
detector.close()