import cv2
import mediapipe as mp
import pyautogui
import math

pyautogui.FAILSAFE = False

mp_hands = mp.solutions.hands
hands = mp_hands.Hands(
    max_num_hands=1,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.7
)

accel_threshold = 0.01   # how fast finger must move to accelerate
accel_power = 1.3        # curvature of acceleration
max_accel = 4.0          # cap to avoid chaos


cam = cv2.VideoCapture(0)
screen_w, screen_h = pyautogui.size()

# Sensitivity for relative cursor motion
sensitivity = 6.0

# Smoothing factor
smooth_factor = 0.3

# Dead-zone threshold to reduce jitter (normalized units)
movement_threshold = 0.004

# Previous fingertip position
prev_fx, prev_fy = None, None

# Click using middle finger
right_click_threshold = 0.04
right_click_ready = True

# Click using thumb finger
left_click_threshold = 0.05
left_click_ready = True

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

        #right click landmarks
        index_finger = hand.landmark[8]
        middle_finger = hand.landmark[12]

        #left click landmarks
        thumb_finger = hand.landmark[4]
        index_bottom = hand.landmark[5]

        

        fx, fy = index_finger.x, index_finger.y

        # ---- RELATIVE MOVEMENT WITH DEAD-ZONE ----
        if prev_fx is not None and prev_fy is not None:

            raw_dx = fx - prev_fx
            raw_dy = fy - prev_fy

            movement_mag = math.sqrt(raw_dx**2 + raw_dy**2)

            # Apply movement only if past threshold
            if movement_mag > movement_threshold:
                # Velocity-based acceleration
                accel = 1 + (movement_mag / accel_threshold) ** accel_power
                accel = min(accel, max_accel)

                dx = raw_dx * sensitivity * smooth_factor * accel * screen_w
                dy = raw_dy * sensitivity * smooth_factor * accel * screen_h

                pyautogui.moveRel(dx, dy)
        
        prev_fx, prev_fy = fx, fy

        # ---- LEFT CLICK GESTURE USING MIDDLE FINGER ----
        right_pinch_dist = distance(index_finger, middle_finger)

        if right_pinch_dist < right_click_threshold and right_click_ready:
            pyautogui.click()
            right_click_ready = False

        if right_pinch_dist >= right_click_threshold:
            right_click_ready = True
        
        # ---- RIGHT CLICK GESTURE USING THUMB FINGER ----
        left_pinch_dist = distance(index_bottom, thumb_finger)
        print(left_pinch_dist)

        if left_pinch_dist < left_click_threshold and left_click_ready:
            pyautogui.click(button='right')
            left_click_ready = False

        if left_pinch_dist >= left_click_threshold:
            left_click_ready = True

    cv2.imshow("Relative Hand Cursor", frame)
    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

cam.release()
cv2.destroyAllWindows()
