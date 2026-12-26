import csv, json, math, os, sys
import cv2
from ultralytics import YOLO

# Chalane ka tareeka:
#   python detect.py                       -> test_video.mp4
#   python detect.py video1.mp4 video2.mp4 -> sab videos ek ke baad ek
# Har video ki GPS file: video1.mp4 -> video1.csv (nahi mili to gps.csv)
# Webcam ke liye: python detect.py 0
videos = sys.argv[1:] or ["test_video.mp4"]
model = YOLO("best.pt")

def load_gps(video):
    base = os.path.splitext(video)[0]
    for name in (base + ".csv", "gps.csv"):
        if os.path.exists(name):
            with open(name) as f:
                return [(float(r["seconds"]), float(r["lat"]), float(r["lon"])) for r in csv.DictReader(f)], name
    return [], None

def metres(a, b):
    dy = (a[0] - b[0]) * 111320
    dx = (a[1] - b[1]) * 111320 * math.cos(math.radians(a[0]))
    return math.hypot(dx, dy)

def save():
    with open("potholes.js", "w") as f:
        f.write("const potholes = " + json.dumps(found) + ";")

found = []   # sab videos ke gaddhe ek hi list me
save()
quit_all = False

for video in videos:
    if quit_all:
        break
    track, gps_name = load_gps(video)
    print("Video:", video, "| GPS:", gps_name or "NAKLI demo location")

    def location(t):
        if track:
            return min(track, key=lambda p: abs(p[0] - t))[1:]
        return 22.0 + t * 0.0001, 79.0

    cap = cv2.VideoCapture(int(video) if video.isdigit() else video)
    if not cap.isOpened():
        print("  Video khul nahi payi, skip:", video)
        continue
    fps = cap.get(cv2.CAP_PROP_FPS) or 30
    frame_no = 0
    before = len(found)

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
                found.append({"lat": pos[0], "lon": pos[1],
                              "conf": round(float(result.boxes.conf.max()), 2), "video": video})
                save()
        cv2.imshow("Pothole detection (q = band)", result.plot())
        if cv2.waitKey(1) & 0xFF == ord("q"):
            quit_all = True
            break

    cap.release()
    print("  ", len(found) - before, "naye gaddhe")

cv2.destroyAllWindows()
print("Kul", len(found), "locations save hui")
