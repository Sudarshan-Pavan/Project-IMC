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

# -------------------- DESKTOP SWIPE TUNING --------------------
desktop_swipe_threshold = 0.12   
desktop_swipe_reset = 0.02
open_palm_start_x = None

# -------------------- ACCELERATION TUNING --------------------
accel_threshold = 0.01
accel_power = 1.3
max_accel = 4.0

# -------------------- CAMERA / SCREEN --------------------
cam = cv2.VideoCapture(0)
screen_w, screen_h = pyautogui.size()

# -------------------- MOTION TUNING --------------------
sensitivity = 6.0
smooth_factor = 0.3
movement_threshold = 0.004

prev_fx, prev_fy = None, None

# -------------------- CLICK / DRAG --------------------
left_click_threshold = 0.04
right_click_threshold = 0.05

drag_hold_time = 0.35
pinch_start_time = None
is_dragging = False
right_click_ready = True

# -------------------- HAND STATE GESTURES --------------------
gesture_hold_frames = 6
gesture_cooldown = 1.5

open_palm_counter = 0
fist_counter = 0
last_gesture_time = 0

# -------------------- HELPERS --------------------
def distance(a, b):
    return math.sqrt((a.x - b.x)**2 + (a.y - b.y)**2)

def finger_extended(tip, pip, wrist):
    return (
        math.dist((tip.x, tip.y), (wrist.x, wrist.y)) >
        math.dist((pip.x, pip.y), (wrist.x, wrist.y))
    )

# -------------------- MAIN LOOP --------------------
while True:
    ret, frame = cam.read()
    if not ret:
        break

    frame = cv2.flip(frame, 1)
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = hands.process(rgb)

    if results.multi_hand_landmarks:
        hand = results.multi_hand_landmarks[0]

        wrist = hand.landmark[0]
        index_finger = hand.landmark[8]
        middle_finger = hand.landmark[12]
        thumb_finger = hand.landmark[4]
        index_bottom = hand.landmark[5]

        fx, fy = index_finger.x, index_finger.y

        # -------------------- HAND STATE DETECTION --------------------
        fingers_extended = [
            finger_extended(hand.landmark[8], hand.landmark[6], wrist),   # index
            finger_extended(hand.landmark[12], hand.landmark[10], wrist), # middle
            finger_extended(hand.landmark[16], hand.landmark[14], wrist), # ring
            finger_extended(hand.landmark[20], hand.landmark[18], wrist)  # pinky
        ]

        # -------------------- OPEN PALM STATE --------------------
        if extended_count == 4:
            open_palm_counter += 1

            if open_palm_start_x is None:
                open_palm_start_x = fx

            horizontal_displacement = fx - open_palm_start_x

        else:
            open_palm_counter = 0
            open_palm_start_x = None

        # -------------------- OPEN PALM SWIPE → DESKTOP SWITCH --------------------
        if (
            open_palm_start_x is not None and
            abs(horizontal_displacement) > desktop_swipe_threshold and
            current_time - last_gesture_time > gesture_cooldown
        ):
            if horizontal_displacement > 0:
                pyautogui.hotkey('win', 'ctrl', 'right')
            else:
                pyautogui.hotkey('win', 'ctrl', 'left')

            last_gesture_time = current_time
            open_palm_start_x = None
            open_palm_counter = 0


        extended_count = sum(fingers_extended)
        current_time = time.time()

        gesture_active = (extended_count == 4 or extended_count == 0)

        # -------------------- MOVEMENT (DISABLED DURING GESTURES) --------------------
        if not gesture_active and prev_fx is not None and prev_fy is not None:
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

        # -------------------- LEFT CLICK / DRAG --------------------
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

        # -------------------- RIGHT CLICK --------------------
        right_pinch_dist = distance(index_bottom, thumb_finger)

        if right_pinch_dist < right_click_threshold and right_click_ready:
            pyautogui.click(button='right')
            right_click_ready = False

        if right_pinch_dist >= right_click_threshold:
            right_click_ready = True

        # -------------------- OPEN PALM → WIN + TAB --------------------
        if extended_count == 4:
            open_palm_counter += 1
        else:
            open_palm_counter = 0

        if (
            open_palm_counter >= gesture_hold_frames and
            current_time - last_gesture_time > gesture_cooldown
        ):
            pyautogui.hotkey('win', 'tab')
            last_gesture_time = current_time
            open_palm_counter = 0

        # -------------------- CLOSED FIST → WIN + D --------------------
        if extended_count == 0:
            fist_counter += 1
        else:
            fist_counter = 0

        if (
            fist_counter >= gesture_hold_frames and
            current_time - last_gesture_time > gesture_cooldown
        ):
            pyautogui.hotkey('win', 'd')
            last_gesture_time = current_time
            fist_counter = 0

    else:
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
