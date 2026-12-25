# Pothole Detection and Mapping System

Detects potholes in road video and shows their locations on a map.

## Features
- Pothole detection with a trained YOLO11n model
- Video processing with OpenCV
- Location tagging from a phone GPS track
- Interactive map with Leaflet and OpenStreetMap

## Files
| File | Use |
|---|---|
| `best.pt` | Trained model |
| `convert.py` | Converts GPS Logger TXT to `gps.csv` |
| `detect.py` | Detects potholes and saves locations |
| `map.html` | Shows potholes on the map |

## How to Run
1. `pip install ultralytics opencv-python`
2. Add your video as `test_video.mp4` and GPS file as `track.txt`
3. `python convert.py`
4. `python detect.py`
5. `python -m http.server`, then open `http://localhost:8000/map.html`

## Future Scope
Live detection with live GPS, severity levels and a mobile app.
