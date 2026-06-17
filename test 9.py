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
drag_hold_time = 0.35  # seconds to trigger drag
pinch_start_time = None
is_dragging = False

def distance(a, b):
    return math.sqrt((a.x - b.x)**2 + (a.y - b.y)**2)

while True:
    ret, frame = cam.read()
    if not ret:
        break

    frame = cv2.flip(frame, 1)
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = hands.process(rgb)

    if results.multi_hand_landmarks:
        hand = results.multi_hand_landmarks[0]

        index_finger = hand.landmark[8]
        middle_finger = hand.landmark[12]
        thumb_finger = hand.landmark[4]
        index_bottom = hand.landmark[5]

        fx, fy = index_finger.x, index_finger.y

        # ---- MOVEMENT (allowed during drag) ----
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

            # Start drag if held long enough
            elif not is_dragging and (time.time() - pinch_start_time) > drag_hold_time:
                pyautogui.mouseDown()
                is_dragging = True

        else:
            # Release logic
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
            pyautogui.click(button='right')
            right_click_ready = False

        if right_pinch_dist >= right_click_threshold:
            right_click_ready = True

    else:
        # Safety reset
        prev_fx, prev_fy = None, None
        pinch_start_time = None
        if is_dragging:
            pyautogui.mouseUp()
            is_dragging = False

    cv2.imshow("Relative Hand Cursor", frame)
    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

cam.release()
cv2.destroyAllWindows()
