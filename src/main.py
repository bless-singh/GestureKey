import cv2 as cv
import mediapipe as mp
import numpy as np
from mediapipe.tasks import python
from mediapipe.tasks.python import vision

from gestures import classify_gesture
from actions import trigger_action
from utils import *

import threading
import pystray
import time



grab_json=import_json()

detector = init_detector(getpath()/'config'/'hand_landmarker.task')
capture = init_camera(grab_json['camera'])

while True:
    ok, frame = capture.read()
    if not ok:
        break

    frame, rgb, mp_image, timestamp_ms = prepare_frame(frame)
    result = detector.detect_for_video(mp_image, timestamp_ms)

    gesture_name = ""
    landmarks=""

    if result.hand_landmarks:
        landmarks = result.hand_landmarks[0]
        gesture_name = classify_gesture(landmarks)
        if gesture_name:
            trigger_action(gesture_name)

    draw_debug_overlay(frame, landmarks, gesture_name) 

    cv.imshow("Step 1 - Hand Landmarks", frame)
    if cv.waitKey(1) & 0xFF == ord("d"):
        break

capture.release()
cv.destroyAllWindows()
detector.close()