import cv2
import mediapipe as mp
import pyautogui
import math
import time

pyautogui.FAILSAFE = False

mp_hands = mp.solutions.hands
hands = mp_hands.Hands(
    max_num_hands=1,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.7
)

# Acceleration tuning
accel_threshold = 0.01
accel_power = 1.3
max_accel = 4.0

cam = cv2.VideoCapture(0)
screen_w, screen_h = pyautogui.size()

# Motion tuning
sensitivity = 6.0
smooth_factor = 0.3
movement_threshold = 0.004

# Previous fingertip position
prev_fx, prev_fy = None, None

# Click thresholds
left_click_threshold = 0.04    # index + middle
right_click_threshold = 0.05  # thumb + index base

left_click_ready = True
right_click_ready = True

# Drag logic
drag_hold_time = 0.35
pinch_start_time = None
is_dragging = False

# ---- NEW: Desktop collapse (Win + D) ----
palm_hold_time = 0.35
palm_start_time = None
desktop_ready = True

def distance(a, b):
    return math.sqrt((a.x - b.x)**2 + (a.y - b.y)**2)

def finger_extended(tip, pip):
    return tip.y < pip.y

while True:
    ret, frame = cam.read()
    if not ret:
        break

    frame = cv2.flip(frame, 1)
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = hands.process(rgb)

    if results.multi_hand_landmarks:
        hand = results.multi_hand_landmarks[0]
        lm = hand.landmark

        index_finger = lm[8]
        middle_finger = lm[12]
        thumb_finger = lm[4]
        index_bottom = lm[5]

        fx, fy = index_finger.x, index_finger.y

        # ---- MOVEMENT ----
        if prev_fx is not None and prev_fy is not None:
            raw_dx = fx - prev_fx
            raw_dy = fy - prev_fy
            movement_mag = math.sqrt(raw_dx**2 + raw_dy**2)

            if movement_mag > movement_threshold:
                accel = 1 + (movement_mag / accel_threshold) ** accel_power
                accel = min(accel, max_accel)

                dx = raw_dx * sensitivity * smooth_factor * accel * screen_w
                dy = raw_dy * sensitivity * smooth_factor * accel * screen_h

                pyautogui.moveRel(dx, dy)

        prev_fx, prev_fy = fx, fy

        # ---- LEFT CLICK / DRAG (INDEX + MIDDLE) ----
        left_pinch_dist = distance(index_finger, middle_finger)

        if left_pinch_dist < left_click_threshold:
            if pinch_start_time is None:
                pinch_start_time = time.time()
            elif not is_dragging and (time.time() - pinch_start_time) > drag_hold_time:
                pyautogui.mouseDown()
                is_dragging = True
        else:
            if pinch_start_time is not None:
                if is_dragging:
                    pyautogui.mouseUp()
                    is_dragging = False
                else:
                    pyautogui.click()
            pinch_start_time = None

        # ---- RIGHT CLICK (THUMB + INDEX BASE) ----
        right_pinch_dist = distance(index_bottom, thumb_finger)

        if right_pinch_dist < right_click_threshold and right_click_ready:
            pyautogui.click(button="right")
            right_click_ready = False

        if right_pinch_dist >= right_click_threshold:
            right_click_ready = True

        # ---- OPEN PALM → WIN + D ----
        palm_open = (
            finger_extended(lm[8], lm[6]) and
            finger_extended(lm[12], lm[10]) and
            finger_extended(lm[16], lm[14]) and
            finger_extended(lm[20], lm[18])
        )

        if palm_open:
            if palm_start_time is None:
                palm_start_time = time.time()
            elif desktop_ready and (time.time() - palm_start_time) > palm_hold_time:
                pyautogui.hotkey("win", "d")
                desktop_ready = False
        else:
            palm_start_time = None
            desktop_ready = True

    else:
        prev_fx, prev_fy = None, None
        pinch_start_time = None
        palm_start_time = None
        desktop_ready = True
        if is_dragging:
            pyautogui.mouseUp()
            is_dragging = False

    cv2.imshow("Hand Cursor Controller", frame)
    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

cam.release()
cv2.destroyAllWindows()
