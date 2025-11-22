# Camera Module - Usage Guide

## Overview

The camera module provides webcam and RTSP stream capture functionality for the Smart Lighting System.

## Features

- ✅ Local webcam support (by index: 0, 1, 2, etc.)
- ✅ RTSP stream support (`rtsp://...`)
- ✅ HTTP/MJPEG stream support (`http://...` or `https://...`) - **For public webcams**
- ✅ Frame rate control (process every Nth frame)
- ✅ Automatic resource management
- ✅ Error handling and connection validation
- ✅ Network stream optimization (reduced buffer for lower latency)

## Usage Examples

### Basic Webcam Capture

```python
from camera.frame_capture import CameraCapture

# Connect to default webcam (index 0)
camera = CameraCapture(source=0, fps=1.0)
camera.connect()

# Read frames
while True:
    frame = camera.read_frame()
    if frame is not None:
        # Process frame
        print(f"Frame shape: {frame.shape}")
        break

camera.release()
```

### Using Context Manager

```python
from camera.frame_capture import CameraCapture

# Automatic connection and cleanup
with CameraCapture(source=0, fps=1.0) as camera:
    frame = camera.read_frame()
    if frame is not None:
        # Process frame
        pass
```

### RTSP Stream Capture

```python
from camera.frame_capture import CameraCapture

# Connect to RTSP stream
rtsp_url = "rtsp://username:password@ip_address:port/stream"
camera = CameraCapture(source=rtsp_url, fps=1.0)
camera.connect()

# Read frames
frame = camera.read_frame()
```

### HTTP/MJPEG Stream Capture (Public Webcams)

```python
from camera.frame_capture import CameraCapture

# Connect to HTTP/MJPEG stream (public webcam)
webcam_url = "http://example.com/video.mjpg"
camera = CameraCapture(source=webcam_url, fps=1.0)
camera.connect()

# Read frames
frame = camera.read_frame()
```

### Command Line Usage

The client now supports camera selection via command line:

```bash
# Use default webcam (index 0)
python src/send_socket.py

# Use specific webcam
python src/send_socket.py --camera 1

# Use RTSP stream
python src/send_socket.py --camera "rtsp://example.com/stream"

# Use HTTP/MJPEG stream (public webcam)
python src/send_socket.py --camera "http://example.com/video.mjpg"

# Adjust frame rate
python src/send_socket.py --camera 0 --fps 2.0

# Connect to remote server
python src/send_socket.py --host 192.168.1.100 --port 8080
```

## Parameters

- **source**: Camera source
  - `int`: Webcam index (0, 1, 2, ...)
  - `str`: RTSP URL (e.g., "rtsp://...") or HTTP/MJPEG URL (e.g., "http://...")
  
- **fps**: Target frames per second
  - Controls how often frames are processed
  - Default: 1.0 (1 frame per second)
  - Higher values = more processing, lower latency

## Integration with Client

The `send_socket.py` client automatically uses the camera module:

1. Connects to specified camera source
2. Captures frames at specified FPS
3. Sends frames to server for processing
4. Displays camera feed in OpenCV window
5. Shows detection results

## Troubleshooting

### Camera not found
- Check if webcam is connected
- Try different camera indices (0, 1, 2)
- Verify camera permissions

### RTSP stream not working
- Verify RTSP URL is correct
- Check network connectivity
- Ensure credentials are correct (if required)

### Low frame rate
- Adjust `fps` parameter
- Check camera capabilities
- Verify network bandwidth (for RTSP)

