import cv2
import mediapipe as mp
import pyautogui

# Initialize
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(max_num_hands=1, 
                       min_detection_confidence=0.7, 
                       min_tracking_confidence=0.7)
mp_draw = mp.solutions.drawing_utils

screen_w, screen_h = pyautogui.size()
cam = cv2.VideoCapture(0)

# Smoothing parameters
smooth_factor = 0.5
prev_x, prev_y = 0, 0

# ROI configuration
roi_fraction = 0.6                 # covers 60% of camera view
vertical_lift_fraction = 0.15      # lifts ROI upward by 15% of frame height

while True:
    success, frame = cam.read()
    if not success:
        break

    frame = cv2.flip(frame, 1)
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = hands.process(rgb)

    h, w, _ = frame.shape

    # ROI size
    roi_w = int(roi_fraction * w)
    roi_h = int(roi_fraction * h)

    # Center horizontally
    roi_x_start = int((w - roi_w) / 2)

    # Lift ROI upward
    roi_y_start = int((h - roi_h) * (1 - vertical_lift_fraction))

    # Draw ROI box (for debugging)
    cv2.rectangle(frame,
                  (roi_x_start, roi_y_start),
                  (roi_x_start + roi_w, roi_y_start + roi_h),
                  (0, 255, 0), 2)

    if results.multi_hand_landmarks:
        hand = results.multi_hand_landmarks[0]

        for id, lm in enumerate(hand.landmark):
            if id == 8:  # Index fingertip
                cx, cy = int(lm.x * w), int(lm.y * h)

                cv2.circle(frame, (cx, cy), 10, (255, 0, 255), -1)

                # Check if fingertip is inside ROI
                if roi_x_start <= cx <= roi_x_start + roi_w and roi_y_start <= cy <= roi_y_start + roi_h:

                    # Normalize fingertip relative to ROI
                    norm_x = (cx - roi_x_start) / roi_w
                    norm_y = (cy - roi_y_start) / roi_h

                    # Map to full screen
                    screen_x = int(norm_x * screen_w)
                    screen_y = int(norm_y * screen_h)

                    # Smooth movement
                    smoothed_x = int(prev_x + smooth_factor * (screen_x - prev_x))
                    smoothed_y = int(prev_y + smooth_factor * (screen_y - prev_y))
                    prev_x, prev_y = smoothed_x, smoothed_y

                    pyautogui.moveTo(smoothed_x, smoothed_y)

        mp_draw.draw_landmarks(frame, hand, mp_hands.HAND_CONNECTIONS)

    cv2.imshow("Hand Tracking Cursor", frame)
    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

cam.release()
cv2.destroyAllWindows()
