# VisionDesk 🖐️💻

A vision-based desktop interaction system that enables touchless computer control using hand gestures. VisionDesk leverages real-time computer vision and gesture recognition to replace traditional mouse interactions with natural hand movements, providing an intuitive Human-Computer Interaction (HCI) experience.

---

## 🚀 Features

- 🖱️ Touchless cursor movement
- 👆 Pinch-based left click
- 🤏 Pinch-and-hold drag & drop
- 🖱️ Right-click gesture
- 🖥️ Virtual desktop switching
- 📋 Windows Task View (Win + Tab)
- 🏠 Show Desktop (Win + D)
- ⚡ Motion acceleration for natural cursor movement
- 🎯 Gesture smoothing and accidental trigger prevention

---

## 🧠 How It Works

VisionDesk uses **MediaPipe Hands** to detect and track 21 hand landmarks in real time.

Instead of mapping cursor position directly to the camera feed, the system tracks **relative finger movement**, resulting in smoother and more natural cursor control.

A gesture recognition engine continuously analyzes finger positions, movement, hold duration, and pinch distance to determine the intended desktop action.

---

## ✨ Supported Gestures

| Gesture | Action |
|---------|--------|
| Index finger movement | Cursor movement |
| Index + Middle finger pinch | Left Click |
| Long pinch | Drag & Drop |
| Thumb + Index pinch | Right Click |
| Open Palm Hold | Windows Task View |
| Closed Fist Hold | Show Desktop |
| Open Palm Swipe | Switch Virtual Desktop |

---

## ⚙️ Engineering Highlights

- Real-time hand tracking using MediaPipe
- Relative cursor movement with motion smoothing
- Dynamic acceleration based on gesture velocity
- Gesture cooldown system to eliminate repeated triggers
- Hold-frame detection for reliable gesture recognition
- Custom pinch detection for click and drag operations
- Windows desktop automation using PyAutoGUI

---

## 🏗️ Project Architecture

```
 Webcam
    │
    ▼
OpenCV Video Capture
    │
    ▼
MediaPipe Hand Tracking
    │
    ▼
Hand Landmark Extraction
    │
    ▼
Gesture Recognition Engine
    │
    ▼
Gesture Decision Logic
    │
    ├────────────── Cursor Movement
    ├────────────── Left Click
    ├────────────── Right Click
    ├────────────── Drag & Drop
    ├────────────── Desktop Switching
    └────────────── Windows Shortcuts
```

---

## 🛠️ Technologies Used

- Python
- OpenCV
- MediaPipe
- PyAutoGUI

---

## 📂 Project Structure

```
VisionDesk/
│
├── VisionDesk.py
├── README.md
└── requirements.txt
```

---

## 💡 Design Decisions

Several design choices were made to improve usability:

- Relative cursor movement instead of absolute mapping
- Motion acceleration for faster large movements
- Cursor smoothing to reduce jitter
- Gesture hold detection to minimize accidental actions
- Cooldown timers to prevent repeated command execution
- Stateful gesture recognition for improved reliability

---

## 🔮 Future Improvements

- Multi-hand gesture support
- Gesture customization interface
- Cross-platform support (Linux/macOS)
- Volume and media controls
- Brightness adjustment
- AI-based gesture personalization
- Custom gesture training
- Voice + gesture multimodal interaction

---

## 📌 Note

VisionDesk was built as a personal project to explore Human-Computer Interaction (HCI), real-time computer vision, and gesture recognition using Python and MediaPipe. The project focuses on creating an intuitive touchless desktop experience through efficient gesture processing and system automation.

---

## 👨‍💻 Author

**Pulipaka Sudarshan Pavan Kumar**

GitHub: *your profile*

LinkedIn: *your profile*
