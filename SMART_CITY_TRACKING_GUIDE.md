# SMART CITY VISION - People Tracking System Guide

## Overview

The `smartcity_people_tracker.py` script is an advanced urban monitoring tool that captures video frames from various camera sources at configurable intervals. It utilizes the YOLOv8 deep learning model for precise object detection and tracking, specifically optimized for people counting in urban environments. The system logs detailed analytics to a CSV file with precise timestamps and provides a real-time visualization dashboard showing people density patterns over time.

## Features

- ✅ **Frame Capture**: Captures frames at configurable intervals (default: 5 seconds)
- ✅ **YOLOv8 Tracking**: Uses Ultralytics YOLOv8 with object tracking capabilities
- ✅ **People Counting**: Detects and counts people in each frame
- ✅ **CSV Logging**: Saves timestamp and people count to CSV file
- ✅ **Real-time Graph**: Displays time-series graph showing people count over time
- ✅ **Multiple Camera Sources**: Supports webcam, RTSP, and HTTP/MJPEG streams
- ✅ **Track IDs**: Shows unique track IDs for each detected person

## Quick Start

### Basic Usage (Default Webcam, 5-second interval)

```bash
cd /home/chou/Smart-City-Vision-master
source venv/bin/activate  # or use 'python -m venv venv' if setting up a new environment
python3 people_tracking_monitor.py
```

### With Custom Camera

```bash
# Use specific webcam index
python3 people_tracking_monitor.py --camera 1

# Use RTSP stream
python3 people_tracking_monitor.py --camera "rtsp://username:password@ip:port/stream"

# Use HTTP/MJPEG stream
python3 people_tracking_monitor.py --camera "http://example.com/video.mjpg"
```

### With Custom Interval

```bash
# Capture every 10 seconds
python3 people_tracking_monitor.py --interval 10

# Capture every 2 seconds
python3 people_tracking_monitor.py --interval 2
```

### Custom CSV Filename

```bash
python3 people_tracking_monitor.py --csv "my_people_data.csv"
```

## Command Line Arguments

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--camera` | str/int | `0` | Camera source: webcam index (0, 1, 2...) or URL |
| `--interval` | float | `5.0` | Time interval between captures in seconds |
| `--model` | str | `yolov8n.pt` | Path to YOLOv8 model file |
| `--csv` | str | `people_count.csv` | Output CSV filename |
| `--confidence` | float | `0.5` | Minimum confidence threshold (0.0-1.0) |

## Output

### CSV File Format

The script creates a CSV file with the following columns:

```csv
date,people_count
2024-01-15 14:30:00,3
2024-01-15 14:30:05,2
2024-01-15 14:30:10,4
2024-01-15 14:30:15,1
```

- **date**: Timestamp in format `YYYY-MM-DD HH:MM:SS`
- **people_count**: Number of people detected in the frame

### Real-time Graph

The script displays a matplotlib graph window showing:
- **X-axis**: Time (formatted as HH:MM:SS)
- **Y-axis**: Elements (People Count)
- **Line**: Blue line showing people count over time
- **Grid**: Grid lines for easier reading

The graph updates in real-time as new data is captured.

### Video Display

The script also shows a video window with:
- Live camera feed
- Bounding boxes around detected people (green boxes)
- Track IDs for each person (if tracking is active)
- Confidence scores
- Frame information overlay:
  - Frame number
  - Current time
  - People count
  - Number of tracked objects

## How It Works

1. **Initialization**:
   - Loads YOLOv8 model (`yolov8n.pt`)
   - Connects to camera source
   - Loads existing CSV data (if file exists)
   - Sets up matplotlib graph

2. **Capture Loop**:
   - Waits for the specified interval (default: 5 seconds)
   - Captures a frame from the camera
   - Runs YOLOv8 tracking on the frame
   - Counts detected people (class 0, confidence > threshold)
   - Saves timestamp and count to CSV
   - Updates the graph
   - Displays annotated frame

3. **Tracking**:
   - Uses YOLOv8's `track()` method (not just `predict()`)
   - Maintains track IDs across frames
   - Persists tracking information between frames

4. **Data Persistence**:
   - Saves to CSV after each capture
   - Appends to existing CSV file if it exists
   - Graph shows all historical data

## Examples

### Example 1: Monitor Default Webcam

```bash
python3 people_tracking_monitor.py
```

This will:
- Use webcam index 0
- Capture every 5 seconds
- Save to `people_count.csv`
- Display real-time graph

### Example 2: Monitor with 10-Second Interval

```bash
python3 people_tracking_monitor.py --interval 10
```

### Example 3: Monitor RTSP Camera

```bash
python3 people_tracking_monitor.py --camera "rtsp://admin:password@192.168.1.100:554/stream1"
```

### Example 4: Custom Output File

```bash
python3 people_tracking_monitor.py --csv "lab_room_occupancy.csv" --interval 3
```

### Example 5: Higher Confidence Threshold

```bash
python3 people_tracking_monitor.py --confidence 0.7
```

This will only count people with confidence > 70% (reduces false positives).

## Stopping the Script

- Press **'q'** in the video window to quit
- Or press **Ctrl+C** in the terminal
- The script will save all data before exiting
- The graph window will remain open until you close it

## Troubleshooting

### Camera Not Found

```bash
# Try different camera indices
python3 people_tracking_monitor.py --camera 0
python3 people_tracking_monitor.py --camera 1
python3 people_tracking_monitor.py --camera 2
```

### No People Detected

- Check camera angle and lighting
- Lower confidence threshold: `--confidence 0.3`
- Ensure people are visible in the frame
- Check that YOLOv8 model file exists (`yolov8n.pt`)

### Graph Not Updating

- Make sure matplotlib window is not minimized
- Check that frames are being captured (look at terminal output)
- Try closing and restarting the script

### CSV File Issues

- Check file permissions in the directory
- Ensure you have write access
- The script will create the file if it doesn't exist

### Performance Issues

- Increase interval: `--interval 10` (capture less frequently)
- Reduce camera resolution (if supported)
- Use a smaller YOLO model (if available)

## Integration with Existing Project

This script uses the existing project components:
- `src/camera/frame_capture.py` - Camera capture module
- `yolov8n.pt` - YOLOv8 model file
- Same dependencies as the main project

## Data Analysis

After running the script, you can analyze the CSV data:

```python
import pandas as pd
import matplotlib.pyplot as plt

# Load data
df = pd.read_csv('people_count.csv')
df['date'] = pd.to_datetime(df['date'])

# Plot
plt.figure(figsize=(12, 6))
plt.plot(df['date'], df['people_count'])
plt.xlabel('Time')
plt.ylabel('People Count')
plt.title('People Count Over Time')
plt.xticks(rotation=45)
plt.grid(True)
plt.tight_layout()
plt.show()

# Statistics
print(f"Average people count: {df['people_count'].mean():.2f}")
print(f"Maximum people count: {df['people_count'].max()}")
print(f"Minimum people count: {df['people_count'].min()}")
```

## Notes

- The script uses **object tracking** (`track()` method), not just detection
- Track IDs help identify the same person across frames
- The graph updates in real-time but may have a slight delay
- CSV file is saved after each capture (not just at the end)
- The script can be stopped and restarted - it will append to existing CSV

