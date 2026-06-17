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

cam = cv2.VideoCapture(0)
screen_w, screen_h = pyautogui.size()

# Movement sensitivity
sensitivity = 7.5
smooth_factor = 0.25

prev_fx, prev_fy = None, None
prev_time = time.time()

# Flick parameters
velocity_threshold = 2.2          # adjust to tune flick sensitivity
flick_cooldown = 0.35             # seconds during which no new flick is allowed
last_flick_time = 0               # timestamp of last flick

while True:
    ret, frame = cam.read()
    if not ret:
        break

    frame = cv2.flip(frame, 1)
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = hands.process(rgb)

    curr_time = time.time()
    dt = curr_time - prev_time
    prev_time = curr_time

    if results.multi_hand_landmarks:
        hand = results.multi_hand_landmarks[0]
        index_finger = hand.landmark[8]

        fx, fy = index_finger.x, index_finger.y

        if prev_fx is not None and prev_fy is not None:
            dx = fx - prev_fx
            dy = fy - prev_fy

            # Apply cursor movement
            mx = dx * sensitivity * smooth_factor * screen_w
            my = dy * sensitivity * smooth_factor * screen_h
            pyautogui.moveRel(mx, my)

            # ---- FLICK DETECTION ----
            vx = dx / dt
            vy = dy / dt
            velocity = math.sqrt(vx*vx + vy*vy)

            # Downward flick = click
            if (
                velocity > velocity_threshold and
                vy > 0 and                         # must be downward
                (curr_time - last_flick_time) > flick_cooldown
            ):
                pyautogui.click()
                last_flick_time = curr_time

        prev_fx, prev_fy = fx, fy

    cv2.imshow("Flick Hand Cursor", frame)
    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

cam.release()
cv2.destroyAllWindows()
