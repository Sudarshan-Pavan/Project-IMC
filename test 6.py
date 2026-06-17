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


cam = cv2.VideoCapture(0)
screen_w, screen_h = pyautogui.size()

# Sensitivity for relative cursor motion
sensitivity = 7.0

# Smoothing factor
smooth_factor = 0.3

# Dead-zone threshold to reduce jitter (normalized units)
movement_threshold = 0.006

# Previous fingertip position
prev_fx, prev_fy = None, None

# Click using middle finger
click_threshold = 0.04
click_ready = True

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

        fx, fy = index_finger.x, index_finger.y

        # ---- RELATIVE MOVEMENT WITH DEAD-ZONE ----
        if prev_fx is not None and prev_fy is not None:

            raw_dx = fx - prev_fx
            raw_dy = fy - prev_fy

            movement_mag = math.sqrt(raw_dx**2 + raw_dy**2)

            # Apply movement only if past threshold
            if movement_mag > movement_threshold:
                dx = raw_dx * sensitivity * smooth_factor * screen_w
                dy = raw_dy * sensitivity * smooth_factor * screen_h
                pyautogui.moveRel(dx, dy)
        
        prev_fx, prev_fy = fx, fy

        # ---- CLICK GESTURE USING MIDDLE FINGER ----
        pinch_dist = distance(index_finger, middle_finger)
        print(pinch_dist)

        if pinch_dist > click_threshold and click_ready:
            pyautogui.click()
            click_ready = False

        if pinch_dist <= click_threshold:
            click_ready = True

    cv2.imshow("Relative Hand Cursor", frame)
    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

cam.release()
cv2.destroyAllWindows()
