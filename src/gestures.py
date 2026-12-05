'''Manually maps and names different hand symbols '''

import math


def distance(p1, p2):
    return math.hypot(p1.x - p2.x, p1.y - p2.y)


def classify_gesture(landmarks):
    palm_size = distance(landmarks[0], landmarks[9])
    if palm_size == 0:
        return None

    thumb_spread = distance(landmarks[4], landmarks[17]) / palm_size
    thumb_open = thumb_spread > 0.85

    fingers = [1 if thumb_open else 0]
    tips = [8, 12, 16, 20]
    pips = [6, 10, 14, 18]

    for tip, pip in zip(tips, pips):
        if landmarks[tip].y < landmarks[pip].y:
            fingers.append(1)
        else:
            fingers.append(0)

    pinch_index = distance(landmarks[4], landmarks[8]) / palm_size < 0.25
    pinch_middle = distance(landmarks[4], landmarks[12]) / palm_size < 0.25
    pinch_ring = distance(landmarks[4], landmarks[16]) / palm_size < 0.25
    pinch_pinky = distance(landmarks[4], landmarks[20]) / palm_size < 0.25

    if pinch_index and fingers[2] == 1 and fingers[3] == 1 and fingers[4] == 1:
        return "ok_sign"
    if pinch_index and fingers[2] == 0:
        return "pinch_index"
    if pinch_middle and fingers[1] == 1:
        return "pinch_middle"
    if pinch_ring and fingers[1] == 1:
        return "pinch_ring"
    if pinch_pinky and fingers[1] == 1:
        return "pinch_pinky"

    if fingers == [1, 1, 1, 1, 1]:
        middle_ring_gap = distance(landmarks[12], landmarks[16]) / palm_size
        if middle_ring_gap > 0.40:
            return "spock"
        return "open_palm"

    if fingers == [0, 1, 1, 0, 0]:
        return "peace"
    if fingers == [0, 0, 0, 0, 0]:
        return "fist"
    if fingers == [0, 1, 0, 0, 0]:
        return "index_point"
    if fingers == [0, 0, 0, 0, 1]:
        return "pinky_up"
    if fingers == [0, 1, 1, 1, 0]:
        return "three_fingers"
    if fingers == [0, 1, 1, 1, 1]:
        return "four_fingers"
    if fingers == [1, 1, 1, 0, 0]:
        return "three_with_thumb"
    if fingers == [1, 1, 1, 1, 0]:
        return "four_with_thumb"
    if fingers == [0, 1, 0, 0, 1]:
        return "rock_on"
    if fingers == [1, 1, 0, 0, 1]:
        return "spiderman"
    if fingers == [1, 0, 0, 0, 1]:
        return "call"
    if fingers == [1, 1, 0, 0, 0]:
        return "l_shape"
    if fingers == [1, 0, 0, 0, 0]:
        if landmarks[4].y < landmarks[2].y:
            return "thumbs_up"
        return "thumbs_down"

    return None