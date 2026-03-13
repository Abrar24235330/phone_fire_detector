import cv2
import numpy as np
import threading
import pygame

# -------------------------------
# Global flags
# -------------------------------
Alarm_Status = False
Fire_Reported = 0

# -------------------------------
# Alarm function using pygame
# -------------------------------
def play_alarm():
    pygame.mixer.init()
    pygame.mixer.music.load(r"C:\Users\HP\Desktop\Phone_ditector\Alarm.wav")
    pygame.mixer.music.play(-1)  # Loop until stopped

# -------------------------------
# Initialize webcam (DirectShow backend)
# -------------------------------
cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)  # Use DirectShow for Windows
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)

if not cap.isOpened():
    print("Error: Could not open webcam.")
    exit()

# -------------------------------
# Fire detection loop
# -------------------------------
while True:
    ret, frame = cap.read()
    if not ret:
        print("Failed to grab frame. Check webcam.")
        break

    # Resize frame for speed
    frame = cv2.resize(frame, (960, 540))

    # Blur and convert to HSV
    blur = cv2.GaussianBlur(frame, (21, 21), 0)
    hsv = cv2.cvtColor(blur, cv2.COLOR_BGR2HSV)

    # Fire color range (orange/yellow)
    lower = np.array([18, 50, 50], dtype="uint8")
    upper = np.array([35, 255, 255], dtype="uint8")

    # Create mask
    mask = cv2.inRange(hsv, lower, upper)
    fire_pixels = cv2.countNonZero(mask)

    # Create red overlay where fire is detected
    overlay = frame.copy()
    overlay[mask > 0] = (0, 0, 255)  # Red overlay
    output = cv2.addWeighted(frame, 0.7, overlay, 0.3, 0)

    # Increment fire report if enough fire pixels
    if fire_pixels > 15000:
        Fire_Reported += 1

    # Show video
    cv2.imshow("Fire Detection", output)
    cv2.imshow("Original Webcam Feed", frame)

    # Trigger alarm once
    if Fire_Reported >= 1 and not Alarm_Status:
        threading.Thread(target=play_alarm, daemon=True).start()
        Alarm_Status = True
        print("🔥 Fire detected! Alarm triggered.")

    # Quit on 'q'
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

# -------------------------------
# Cleanup
# -------------------------------
cap.release()
cv2.destroyAllWindows()

# Stop alarm safely
if pygame.mixer.get_init():
    pygame.mixer.music.stop()
    pygame.mixer.quit()
