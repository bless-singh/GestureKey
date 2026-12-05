# Hand Gesture Desktop Shortcuts

An invisible, real-time hand gesture automation engine built with MediaPipe, OpenCV, `pynput`, and `pystray`. It runs silently in the system tray, translates 22 scale- and orientation-invariant hand poses into custom keyboard shortcuts and mouse actions, and supports live configuration hot-reloading.

---

## Features
* **22 Built-in Hand Gestures:** Geometric classification normalized by palm size so gestures work reliably regardless of hand distance or palm orientation.
* **Headless System Tray Operation:** Runs completely in the background without cluttering the screen or taskbar.
* **Safe Calibration Mode:** Toggle **Show Camera Preview** from the tray icon to inspect landmarks and test gesture detection while shortcut execution is automatically muted.
* **Live Hot-Reloading (`config.json`):** Edit and save `config/config.json` to update keybindings, cooldowns, or camera settings immediately without restarting the application.

---

## System Architecture

```text
+--------------------+     +-----------------------+     +---------------------+
|   Webcam Stream    | --> | MediaPipe Landmarker  | --> |     gestures.py     |
|    (OpenCV BGR)    |     |  (21 Hand Keypoints)  |     | (Normalized Ratios) |
+--------------------+     +-----------------------+     +---------------------+
                                                                    |
                                                                    v
+--------------------+     +-----------------------+     +---------------------+
|  System Tray UI    | <-> |     Shared State      | --> |     actions.py      |
| (pystray Main Thd) |     | (Pause / Preview / Q) |     | (pynput + HotReload)|
+--------------------+     +-----------------------+     +---------------------+

Shortcuts-through-mediapipe/
├── config/
│   ├── config.json 
│   ├── hand_landmarker.task     # Pre-trained MediaPipe hand landmark model        
├── src/
│   ├── main.pyw             # Entry point: multi-threaded vision loop & system tray controller
│   ├── gestures.py          # Geometric classification for 22 hand poses
│   ├── actions.py           # JSON hot-reloading & pynput keyboard/mouse execution
│   └── utils.py             # Shared helpers for camera, detector, frame prep, and paths
├── requirements.txt         # Python dependencies
└── README.md

## Installation & Usage (v1.0.0)

### 1. Clone the Repository
```bash
git clone [https://github.com/](https://github.com/)<your-username>/Shortcuts-through-mediapipe.git
cd Shortcuts-through-mediapipe
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```
*(Ensure `hand_landmarker.task` is placed in the root `Shortcuts-through-mediapipe/` directory if it is excluded from Git tracking.)*

### 3. Run the Application
* **Windows (Silent / No Console):** Double-click `src/main.pyw` or run:
  ```powershell
  pythonw src/main.pyw
  ```
* **macOS / Linux (or Terminal Debug Mode):**
  ```bash
  python3 src/main.pyw
  ```
  *(On macOS, grant **Camera** and **Accessibility** permissions to your terminal/Python runtime under **System Settings → Privacy & Security** when prompted.)*

### System Tray Controls
Right-click the green circular icon in your system tray (or menu bar) to access:
* **Show Camera Preview:** Opens the calibration window showing live hand landmarks and detected gesture labels (shortcuts are muted while active).
* **Pause Tracking:** Temporarily suspends webcam capture and gesture detection to save CPU.
* **Edit Shortcuts (config.json):** Opens `config/config.json` in your default editor.
* **Quit:** Releases the webcam and shuts down the application cleanly.