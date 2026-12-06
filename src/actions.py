import time
from pynput.keyboard import Controller as KeyboardController, Key
from pynput.mouse import Button, Controller as MouseController
from utils import import_json, getpath, get_file_mtime

keyboard = KeyboardController()
mouse = MouseController()

config_data=import_json()

KEY_MAP = {
    "ctrl": Key.ctrl,
    "shift": Key.shift,
    "alt": Key.alt,
    "win": Key.cmd,
    "cmd": Key.cmd,
    "command": Key.cmd,
    "space": Key.space,
    "enter": Key.enter,
    "tab": Key.tab,
    "esc": Key.esc,
    "escape": Key.esc,
    "backspace": Key.backspace,
    "back":Key.backspace,
    "delete": Key.delete,
    "up": Key.up,
    "down": Key.down,
    "left": Key.left,
    "right": Key.right,
    "volume_up": Key.media_volume_up,
    "volume_down": Key.media_volume_down,
    "volume_mute": Key.media_volume_mute,
    "play_pause": Key.media_play_pause,
}

BUTTON_MAP = {
    "left": Button.left,
    "right": Button.right,
    "middle": Button.middle,
}

COOLDOWN_SECONDS = config_data['cooldown_seconds']
config_path=getpath()/'config'/'config.json'

last_trigger_time = 0.0
last_config_mtime=get_file_mtime(config_path)

def reload_config_if_changed():  # dynamically reload the config json so you dont have to restart the app if you change a key bind
    global config_data, last_config_mtime
    current_mtime = get_file_mtime(config_path)
    if current_mtime != last_config_mtime:
        config_data = import_json()
        last_config_mtime = current_mtime

def resolve_key(key_name):  # converts eg: ctrl to key.ctrl so pyinput can read it
    lower = key_name.lower()
    if lower in KEY_MAP:
        return KEY_MAP[lower]
    return lower

def run_binding(binding):
    action = binding.get("action")

    if action == "key":
        key = resolve_key(binding["key"])
        keyboard.press(key)
        keyboard.release(key)

    elif action == "hotkey":
        keys=[]
        for k in binding['keys']:
            keys.append(resolve_key(k))
        for k in keys:
            keyboard.press(k)
        for k in reversed(keys):
            keyboard.release(k)

    elif action == "click":
        btn = BUTTON_MAP.get(binding.get("button", "left"), Button.left)
        mouse.click(btn)

    elif action == "scroll":
        mouse.scroll(0, binding.get("dy", 0))

def trigger_action(gesture_name):
    global last_trigger_time

    reload_config_if_changed()

    shortcuts = config_data.get("shortcuts", {})
    binding = shortcuts.get(gesture_name)
    if not binding:
        return

    now = time.monotonic()
    cooldown = config_data.get("cooldown_seconds", 0.8)
    if (now - last_trigger_time) < cooldown:
        return

    run_binding(binding)
    last_trigger_time = now