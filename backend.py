import cv2
from ultralytics import YOLO
import time
import requests

# ================= CONFIG =================
CAMERA_INDEX = 2
EMPTY_TIMEOUT = 10  # seconds for demo
ESP_IP = "192.168.1.12"
# ==========================================

print("Powerloop starting...")
print("-----------------------------------")

model = YOLO("yolov8n.pt")

cap = cv2.VideoCapture(CAMERA_INDEX, cv2.CAP_DSHOW)

last_person_time = time.time()
relay_state = "OFF"   # Start OFF

def send_relay(state):
    try:
        requests.get(f"http://{ESP_IP}/relay?state={state}", timeout=2)
        print(f"[ESP32] Relay -> {state}")
    except:
        print("ESP32 connection failed")

while True:
    ret, frame = cap.read()
    if not ret:
        break

    results = model(frame, imgsz=640, conf=0.4, classes=[0], verbose=False)

    person_detected = False

    for r in results:
        if len(r.boxes) > 0:
            person_detected = True
            last_person_time = time.time()

        for box in r.boxes:
            x1, y1, x2, y2 = map(int, box.xyxy[0])
            cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)

    time_empty = int(time.time() - last_person_time)

    # -------- LOGIC --------
    if person_detected:
        if relay_state != "ON":
            send_relay("ON")
            relay_state = "ON"

    elif time_empty >= EMPTY_TIMEOUT:
        if relay_state != "OFF":
            send_relay("OFF")
            relay_state = "OFF"
    # -----------------------

    cv2.putText(frame, f"STATE: {relay_state}", (20, 40),
                cv2.FONT_HERSHEY_SIMPLEX, 0.9,
                (0, 255, 0) if relay_state == "ON" else (0, 0, 255), 2)

    cv2.putText(frame, f"EMPTY TIME: {time_empty}s", (20, 75),
                cv2.FONT_HERSHEY_SIMPLEX, 0.8,
                (255, 255, 255), 2)

    cv2.imshow("Powerloop", frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()