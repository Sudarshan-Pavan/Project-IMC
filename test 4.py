import cv2
import mediapipe as mp
import pyautogui

pyautogui.FAILSAFE = False

mp_hands = mp.solutions.hands
hands = mp_hands.Hands(
    max_num_hands=1,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.7
)

cam = cv2.VideoCapture(0)
screen_w, screen_h = pyautogui.size()

# Sensitivity factor (increase for faster cursor movement)
sensitivity = 7.5

# Smoothing factor to avoid jitter
smooth_factor = 0.25

# To store previous frame's fingertip position
prev_fx, prev_fy = None, None

while True:
    ret, frame = cam.read()
    if not ret:
        break

    frame = cv2.flip(frame, 1)
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = hands.process(rgb)

    if results.multi_hand_landmarks:
        hand = results.multi_hand_landmarks[0]
        fingertip = hand.landmark[8]  # Index fingertip

        fx, fy = fingertip.x, fingertip.y

        if prev_fx is not None and prev_fy is not None:
            dx = fx - prev_fx
            dy = fy - prev_fy

            # smoother motion
            dx = dx * sensitivity * smooth_factor * screen_w
            dy = dy * sensitivity * smooth_factor * screen_h

            # move cursor relative
            pyautogui.moveRel(dx, dy)

        prev_fx, prev_fy = fx, fy

    cv2.imshow("Relative Hand Cursor", frame)
    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

cam.release()
cv2.destroyAllWindows()


