import csv
from datetime import datetime

START = 5  # Record dabane ke kitne second baad video shuru hui

with open("track.txt", encoding="utf-8-sig") as f:
    rows = [r for r in csv.DictReader(f) if r["type"] == "T"]
first = datetime.fromisoformat(rows[0]["date time"])

with open("gps.csv", "w", newline="") as f:
    out = csv.writer(f)
    out.writerow(["seconds", "lat", "lon"])
    for r in rows:
        t = (datetime.fromisoformat(r["date time"]) - first).total_seconds() - START
        out.writerow([t, r["latitude"], r["longitude"]])
print(len(rows), "points")
