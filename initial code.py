import cv2
import mediapipe as mp
import math

# Initialize MediaPipe
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(max_num_hands=1, min_detection_confidence=0.7)
mp_draw = mp.solutions.drawing_utils

def get_palm_center(landmarks):
    indices = [0, 1, 5, 9, 13, 17]
    x = sum(landmarks[i].x for i in indices) / len(indices)
    y = sum(landmarks[i].y for i in indices) / len(indices)
    z = sum(landmarks[i].z for i in indices) / len(indices)
    return x, y, z

def euclidean_distance(p1, p2):
    return math.sqrt(
        (p1.x - p2.x)**2 +
        (p1.y - p2.y)**2 +
        (p1.z - p2.z)**2
    )

# Finger state function with handedness awareness
import numpy as np

def to_np(lm):
    return np.array([lm.x, lm.y, lm.z])

def get_finger_states(hand_landmarks, hand_label):
    lm = hand_landmarks.landmark
    
    # Palm points for computing palm center + normal
    palm_ids = [0, 1, 5, 9, 13, 17]
    palm_points = np.array([to_np(lm[i]) for i in palm_ids])
    palm_center = palm_points.mean(axis=0)

    # Palm plane normal (using wrist–index base–pinky base triangle)
    p0 = to_np(lm[0])
    p1 = to_np(lm[5])
    p2 = to_np(lm[17])
    palm_normal = np.cross(p1 - p0, p2 - p0)
    palm_normal /= np.linalg.norm(palm_normal) + 1e-6

    finger_states = []

    # ---------- Thumb ----------
    thumb_tip = to_np(lm[4])
    thumb_mcp = to_np(lm[2])   # base of thumb

    thumb_vec = thumb_tip - thumb_mcp
    thumb_vec /= np.linalg.norm(thumb_vec) + 1e-6

    # Thumb is extended if pointing outward relative to palm normal
    thumb_open = np.dot(thumb_vec, palm_normal) > 0.15
    finger_states.append(1 if thumb_open else 0)

    # ---------- Other Fingers ----------
    tip_ids = [8, 12, 16, 20]
    pip_ids = [6, 10, 14, 18]  # mid-joints

    for tip_id, pip_id in zip(tip_ids, pip_ids):
        tip = to_np(lm[tip_id])
        pip = to_np(lm[pip_id])

        finger_vec = tip - pip
        finger_vec /= np.linalg.norm(finger_vec) + 1e-6

        palm_vec = pip - palm_center
        palm_vec /= np.linalg.norm(palm_vec) + 1e-6

        # When finger_vec points roughly outward in same direction as palm_vec → finger is open
        is_open = np.dot(finger_vec, palm_vec) > 0.5
        finger_states.append(1 if is_open else 0)

    return finger_states

# Webcam
cap = cv2.VideoCapture(0)

while True:
    success, img = cap.read()
    img = cv2.flip(img, 1)  # Horizontal flip
    img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    results = hands.process(img_rgb)

    if results.multi_hand_landmarks and results.multi_handedness:
        for hand_landmarks, hand_handedness in zip(results.multi_hand_landmarks, results.multi_handedness):
            label = hand_handedness.classification[0].label  # 'Left' or 'Right'

            # Draw the hand and connections
            mp_draw.draw_landmarks(img, hand_landmarks, mp_hands.HAND_CONNECTIONS)

            h, w, _ = img.shape
            cx, cy, cz = get_palm_center(hand_landmarks.landmark)
            cv2.circle(img, (int(cx * w), int(cy * h)), 5, (0, 0, 255), -1)


            # Get finger states
            finger_states = get_finger_states(hand_landmarks, label)
            #print(f"{label} hand | Finger States: {finger_states}")

    cv2.imshow("Hand Tracker", img)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
