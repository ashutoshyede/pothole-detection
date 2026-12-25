import csv, json, math, os
import cv2
from ultralytics import YOLO

VIDEO = "test_video.mp4"   # webcam ke liye 0
model = YOLO("best.pt")

# gps.csv columns: seconds,lat,lon (seconds = video start se time)
track = []
if os.path.exists("gps.csv"):
    with open("gps.csv") as f:
        track = [(float(r["seconds"]), float(r["lat"]), float(r["lon"])) for r in csv.DictReader(f)]
else:
    print("gps.csv nahi mili: NAKLI demo location use hogi")

def location(t):
    if track:
        return min(track, key=lambda p: abs(p[0] - t))[1:]
    return 22.0 + t * 0.0001, 79.0

def metres(a, b):
    dy = (a[0] - b[0]) * 111320
    dx = (a[1] - b[1]) * 111320 * math.cos(math.radians(a[0]))
    return math.hypot(dx, dy)

def save():
    with open("potholes.js", "w") as f:
        f.write("const potholes = " + json.dumps(found) + ";")

found = []
save()
cap = cv2.VideoCapture(VIDEO)
fps = cap.get(cv2.CAP_PROP_FPS) or 30
frame_no = 0

while True:
    ok, frame = cap.read()
    if not ok:
        break
    frame_no += 1
    t = frame_no / fps
    result = model(frame, conf=0.5, verbose=False)[0]
    if len(result.boxes):
        pos = location(t)
        if all(metres(pos, (p["lat"], p["lon"])) > 10 for p in found):
            found.append({"lat": pos[0], "lon": pos[1], "conf": round(float(result.boxes.conf.max()), 2)})
            save()
    cv2.imshow("Pothole detection (q = band)", result.plot())
    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

cap.release()
cv2.destroyAllWindows()
print(len(found), "locations save hui")
