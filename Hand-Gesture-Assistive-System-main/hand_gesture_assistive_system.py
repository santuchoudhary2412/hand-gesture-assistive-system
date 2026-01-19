#!/usr/bin/env python
# coding: utf-8

# ================= AUTO INSTALL =================
import sys
import subprocess

def install(pkg):
    subprocess.check_call([sys.executable, "-m", "pip", "install", pkg])

try:
    import cv2
except ImportError:
    install("opencv-python")
    import cv2

try:
    import cvzone
except ImportError:
    install("cvzone")
    import cvzone

try:
    import mediapipe
except ImportError:
    install("mediapipe")
    import mediapipe

try:
    import pygame
except ImportError:
    install("pygame")
    import pygame

# ================= IMPORTS =================
import os
import time
import warnings
import webbrowser
import urllib.parse
from cvzone.HandTrackingModule import HandDetector

warnings.filterwarnings("ignore", category=UserWarning)

# ================= WHATSAPP ALERT CONFIG =================
CAREGIVER_PHONE = "919960293652"   # WITHOUT + sign
last_alert_time = 0
ALERT_COOLDOWN = 20  # seconds

def send_whatsapp_alert(message):
    global last_alert_time
    if time.time() - last_alert_time > ALERT_COOLDOWN:
        encoded_msg = urllib.parse.quote(message)
        url = f"https://wa.me/{CAREGIVER_PHONE}?text={encoded_msg}"
        webbrowser.open(url)
        print("🚨 WhatsApp alert triggered")
        last_alert_time = time.time()

# ================= AUDIO INIT =================
pygame.mixer.init()

# ================= CAMERA =================
cap = cv2.VideoCapture(0)
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

# ================= PATHS =================
BASE_DIR = os.getcwd()
FINGER_IMG_PATH = os.path.join(BASE_DIR, "FingerImages")
ACTION_IMG_PATH = os.path.join(BASE_DIR, "ActionImages")
AUDIO_PATH = os.path.join(BASE_DIR, "Audio")

# ================= LOAD FINGER COUNTER IMAGES =================
counterList = [None] * 6
for i in range(6):
    for ext in ["png", "jpg", "jpeg"]:
        path = os.path.join(FINGER_IMG_PATH, f"{i}.{ext}")
        if os.path.exists(path):
            img = cv2.imread(path)
            counterList[i] = cv2.resize(img, (150, 150))
            break

# ================= LOAD ACTION IMAGES =================
actionImages = {}
for i in range(6):
    for ext in ["png", "jpg", "jpeg"]:
        path = os.path.join(ACTION_IMG_PATH, f"{i}.{ext}")
        if os.path.exists(path):
            img = cv2.imread(path)
            actionImages[i] = cv2.resize(img, (640, 480))
            break

# ================= LOAD AUDIO FILES =================
actionAudio = {}
for i in range(6):
    for ext in ["mp3", "wav", "ogg"]:
        path = os.path.join(AUDIO_PATH, f"{i}.{ext}")
        if os.path.exists(path):
            actionAudio[i] = pygame.mixer.Sound(path)
            break

# ================= HAND DETECTOR =================
detector = HandDetector(maxHands=1, detectionCon=0.8)

# ================= STATE =================
lastFingers = -1

# ================= MAIN LOOP =================
while True:
    success, img = cap.read()
    if not success:
        break

    hands, img = detector.findHands(img)
    totalFingers = 0

    if hands:
        hand = hands[0]
        fingers = detector.fingersUp(hand)
        totalFingers = fingers.count(1)

    # Show counter image
    if totalFingers < len(counterList) and counterList[totalFingers] is not None:
        img[0:150, 0:150] = counterList[totalFingers]

    cv2.putText(img, f"{totalFingers} Fingers",
                (10, 450), cv2.FONT_HERSHEY_PLAIN,
                3, (255, 0, 0), 3)

    cv2.imshow("Patient Assistance System", img)

    if totalFingers in actionImages:
        cv2.imshow("Action Output", actionImages[totalFingers])

    # ===== AUDIO + WHATSAPP ALERT (EMERGENCY ONLY) =====
    if totalFingers != lastFingers:
        pygame.mixer.stop()

        if totalFingers in actionAudio:
            actionAudio[totalFingers].play()

        # 🚨 EMERGENCY = 5 fingers
        if totalFingers == 5:
            send_whatsapp_alert("🚨 EMERGENCY! Patient needs immediate help")

        lastFingers = totalFingers

    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

# ================= CLEANUP =================
cap.release()
pygame.mixer.quit()
cv2.destroyAllWindows()  