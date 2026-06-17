import cv2
import mediapipe as mp
import pyautogui

# Initialize
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(max_num_hands=1, min_detection_confidence=0.7, min_tracking_confidence=0.7)
mp_draw = mp.solutions.drawing_utils

screen_w, screen_h = pyautogui.size()
cam = cv2.VideoCapture(0)

# Smoothing parameters
smooth_factor = 0.5
prev_x, prev_y = 0, 0

while True:
    success, frame = cam.read()
    if not success:
        break

    frame = cv2.flip(frame, 1)  # more intuitive mirror
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = hands.process(rgb)

    if results.multi_hand_landmarks:
        hand = results.multi_hand_landmarks[0]
        for id, lm in enumerate(hand.landmark):
            if id == 8:  # index fingertip
                h, w, _ = frame.shape
                cx, cy = int(lm.x * w), int(lm.y * h)

                # Map camera coords to screen coords
                screen_x = int(lm.x * screen_w)
                screen_y = int(lm.y * screen_h)

                # Smooth movement
                smoothed_x = int(prev_x + smooth_factor * (screen_x - prev_x))
                smoothed_y = int(prev_y + smooth_factor * (screen_y - prev_y))
                prev_x, prev_y = smoothed_x, smoothed_y

                pyautogui.moveTo(smoothed_x, smoothed_y)

                cv2.circle(frame, (cx, cy), 10, (255, 0, 255), -1)

        mp_draw.draw_landmarks(frame, hand, mp_hands.HAND_CONNECTIONS)

    cv2.imshow("Hand Tracking Cursor", frame)
    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

cam.release()
cv2.destroyAllWindows()