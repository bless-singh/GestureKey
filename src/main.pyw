import cv2 as cv

from gestures import classify_gesture
from actions import trigger_action
from utils import *

import threading
import pystray
import time

state = {
    "running": True,
    "paused": False,
    "show_preview": False,
}

grab_json=import_json()

def vision_loop(): # main loop for mediapipe
    detector = init_detector(getpath()/'config'/'hand_landmarker.task')
    capture = init_camera(grab_json['camera'])
    preview_open=False

    while state['running']:

        if state['paused']:
            if preview_open:
                cv.destroyAllWindows()
                preview_open = False
            time.sleep(0.1)
            continue


        ok, frame = capture.read()
        if not ok:
            time.sleep(0.05)
            continue

        frame, rgb, mp_image, timestamp_ms = prepare_frame(frame)
        result = detector.detect_for_video(mp_image, timestamp_ms)

        gesture_name = ""
        landmarks=""

        if result.hand_landmarks:
            landmarks = result.hand_landmarks[0]
            gesture_name = classify_gesture(landmarks)
            if gesture_name and not state["show_preview"]:
                trigger_action(gesture_name)

        if state["show_preview"]:
            draw_debug_overlay(frame, landmarks, gesture_name)
            cv.imshow("Gesture Calibration", frame)
            cv.waitKey(1)
            preview_open = True
        elif preview_open:
            cv.destroyAllWindows()
            preview_open = False

    capture.release()
    cv.destroyAllWindows()
    detector.close()

def run_tray_loop(): #main loop for the system tray
    def toggle_preview(icon, item):
        state["show_preview"] = not state["show_preview"]

    def toggle_pause(icon, item):
        state["paused"] = not state["paused"]

    def edit_shortcuts(icon, item):
        open_file_in_editor(getpath()/'config'/'config.json')

    def quit_app(icon, item):
        state["running"] = False
        icon.stop()

    menu = pystray.Menu(
        pystray.MenuItem("Show Camera Preview", toggle_preview, checked=lambda item: state["show_preview"]),
        pystray.MenuItem("Pause Tracking", toggle_pause, checked=lambda item: state["paused"]),
        pystray.MenuItem("Edit Shortcuts (config.json)", edit_shortcuts),
        pystray.MenuItem("Quit", quit_app),
    )

    icon = pystray.Icon("GestureShortcuts", create_tray_image(), "Hand Gesture Shortcuts", menu)
    icon.run()

if __name__ == "__main__":
    worker = threading.Thread(target=vision_loop, daemon=True)
    worker.start()
    run_tray_loop()

'''We have to use threading to run 2 infinite loops simultaneously. From what i understand when we do
    worker.start it starts vision_loop as a process visible in taskmanager. Then we run the system tray in the main thread
    (for some reason windows requires it to be in the main thread)'''