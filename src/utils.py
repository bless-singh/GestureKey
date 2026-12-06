import time
import cv2 as cv
import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision

import json
from pathlib import Path
import os
from PIL import Image, ImageDraw
import subprocess
import sys

'''miscellaneous functions 
    create_tray_image() makes the green dot icon in your system tray
    open_file_in_editor() allows you to dynamically change the json file. It also adds support for macOS
    get_file_mtime() to dynamically change the json we need to know when relative to the start the change occured, so this keeps a log of time
    Rest of the functions are self explanatory and related to mediapipe'''

def getpath():
    if getattr(sys, "frozen", False):
        if sys.platform == "darwin":
            return Path(sys.executable).resolve().parents[3]
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent.parent

def import_json():
    with open(getpath()/'config'/'config.json', "r", encoding="utf-8") as file:
        return json.load(file)

def create_tray_image():
    image = Image.new("RGB", (64, 64), (30, 30, 30))
    draw = ImageDraw.Draw(image)
    draw.ellipse((14, 14, 50, 50), fill=(88, 205, 54))
    return image

def open_file_in_editor(file_path):
    target = str(file_path)
    if sys.platform == "win32":
        os.startfile(target)
    elif sys.platform == "darwin":
        subprocess.run(["open", target], check=False)
    else:
        subprocess.run(["xdg-open", target], check=False)

def get_file_mtime(file_path):
    return file_path.stat().st_mtime

def init_detector(model_path):
    base_options = python.BaseOptions(model_asset_path=str(model_path))
    options = vision.HandLandmarkerOptions(
        base_options=base_options,
        running_mode=vision.RunningMode.VIDEO,
        num_hands=1,
        min_hand_detection_confidence=0.6,
        min_tracking_confidence=0.6,
    )
    return vision.HandLandmarker.create_from_options(options)

def init_camera(camera_index=0, width=640, height=480):
    capture = cv.VideoCapture(camera_index)
    capture.set(cv.CAP_PROP_FRAME_WIDTH, width)
    capture.set(cv.CAP_PROP_FRAME_HEIGHT, height)
    return capture

def prepare_frame(frame):
    flipped = cv.flip(frame, 1)
    rgb = cv.cvtColor(flipped, cv.COLOR_BGR2RGB)
    mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
    timestamp_ms = int(time.monotonic() * 1000)
    return flipped,rgb, mp_image, timestamp_ms

def draw_debug_overlay(frame, landmarks, gesture_name):
    if landmarks:
        height, width, _ = frame.shape
        for lm in landmarks:
            cx = int(lm.x * width)
            cy = int(lm.y * height)
            cv.circle(frame, (cx, cy), 4, (0, 255, 0), -1)

    label = gesture_name if gesture_name else "None"
    cv.putText(frame, f"Gesture: {label}", (15, 40), cv.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)    

