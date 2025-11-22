# SmartCityVision Project - Process & Architecture Analysis

## 📋 Project Overview

**SmartCityVision** is a **Smart Lighting System** that uses computer vision and AI to detect people in camera feeds and count them in real-time. The system is designed for smart city applications where lighting systems can be controlled based on occupancy detection.

### Core Purpose
- Capture video frames from cameras (webcam, RTSP, or HTTP/MJPEG streams)
- Send frames to a server for AI-based person detection
- Count people in real-time using YOLOv8 object detection
- Enable smart lighting control based on occupancy

---

## 🏗️ Architecture Overview

The system follows a **Client-Server architecture** with the following components:

```
┌─────────────────┐         ┌─────────────────┐
│   Camera Feed   │         │  YOLOv8 Model   │
│  (Webcam/RTSP)  │────────▶│   (yolov8n.pt)  │
└─────────────────┘         └─────────────────┘
         │                           │
         │                           │
         ▼                           ▼
┌─────────────────┐         ┌─────────────────┐
│  Client         │────────▶│  Server         │
│  (send_socket)  │  TCP    │  (receive_socket)│
└─────────────────┘         └─────────────────┘
         │                           │
         │                           │
         ▼                           ▼
    Display Frame              Count People
```

---

## 🔄 Process Flow

### **Phase 1: Camera Capture (Client Side)**

1. **Initialization**
   - Client (`send_socket.py`) starts and connects to a camera source
   - Camera source can be:
     - Local webcam (index: 0, 1, 2, etc.)
     - RTSP stream (`rtsp://...`)
     - HTTP/MJPEG stream (`http://...` or `https://...`)
   - Camera module (`frame_capture.py`) handles connection and frame rate control

2. **Frame Capture**
   - Frames are captured at a configurable FPS (default: 1.0 fps)
   - Frames are resized if they exceed max dimensions (default: 1280x720)
   - Frame rate control prevents processing too many frames

3. **Display**
   - Client displays the camera feed in an OpenCV window
   - Shows frame counter overlay

### **Phase 2: Data Transmission**

1. **Serialization**
   - Frame (numpy array) is serialized using `pickle`
   - Serialized data is sent over TCP socket to server

2. **Protocol**
   - Client sends: `[pickled_frame_data] + "foto"` (marker)
   - Server receives data in chunks (4096 bytes) until "foto" marker is found
   - Server reconstructs the frame from received chunks

### **Phase 3: AI Processing (Server Side)**

1. **Frame Reception**
   - Server (`receive_socket.py`) listens on port 8080 (default)
   - Receives and reconstructs frame from client
   - Validates frame data

2. **YOLOv8 Detection**
   - Loads pre-trained YOLOv8 nano model (`yolov8n.pt`)
   - Runs inference on the received frame
   - Detects objects in the frame

3. **Person Counting**
   - Filters detections for "person" class (class_id = 0)
   - Applies confidence threshold (> 0.5)
   - Counts number of people detected

4. **Response**
   - Server sends person count back to client
   - Client displays the count

### **Phase 4: Continuous Loop**

The process repeats continuously:
- Client captures frame → sends to server
- Server processes → returns count
- Client displays result
- Loop continues until user presses 'q'

---

## 📁 Project Structure

```
SmartCityVision/
│
├── src/
│   ├── camera/
│   │   ├── __init__.py
│   │   ├── frame_capture.py      # Camera capture module (webcam/RTSP/HTTP)
│   │   └── README.md              # Camera module documentation
│   │
│   ├── send_socket.py             # CLIENT: Captures frames, sends to server
│   ├── receive_socket.py          # SERVER: Receives frames, runs YOLO, counts people
│   └── extract_frames.py          # Utility: Screen capture with mouse selection
│
├── test_camera.py                 # Test script for camera functionality
├── find_webcam_url.py             # Utility: Test public webcam URLs
├── extract_stream_url.py          # Utility: Extract stream URLs from web pages
├── extract_skyline_url.py         # Utility: Extract skyline webcam URLs
│
├── yolov8n.pt                     # YOLOv8 nano pre-trained model (19KB)
├── requirements.txt               # Python dependencies
├── QUICK_START.md                 # Quick start guide
└── myenv/                         # Virtual environment
```

---

## 🔧 Key Components

### 1. **Camera Module** (`src/camera/frame_capture.py`)

**Purpose**: Unified interface for camera capture from multiple sources

**Features**:
- ✅ Local webcam support (by index)
- ✅ RTSP stream support
- ✅ HTTP/MJPEG stream support (for public webcams)
- ✅ Frame rate control (FPS limiting)
- ✅ Automatic resource management (context manager)
- ✅ Connection validation
- ✅ Network stream optimization (reduced buffer for low latency)

**Key Methods**:
- `connect()`: Establish connection to camera source
- `read_frame()`: Read next frame with FPS control
- `release()`: Clean up resources
- `get_info()`: Get camera properties (width, height, fps)

### 2. **Client** (`src/send_socket.py`)

**Purpose**: Capture frames and send them to server for processing

**Responsibilities**:
- Initialize camera connection
- Capture frames at specified FPS
- Resize frames if needed (max 1280x720)
- Serialize frames using pickle
- Send frames over TCP socket
- Display camera feed with overlay
- Receive and display person count from server

**Configuration**:
- `--host`: Server address (default: localhost)
- `--port`: Server port (default: 8080)
- `--camera`: Camera source (index or URL)
- `--fps`: Frames per second (default: 1.0)
- `--max-width`: Max frame width (default: 1280)
- `--max-height`: Max frame height (default: 720)

### 3. **Server** (`src/receive_socket.py`)

**Purpose**: Receive frames, run AI detection, count people

**Responsibilities**:
- Listen for client connections
- Receive serialized frames from clients
- Reconstruct frames from TCP chunks
- Load YOLOv8 model
- Run object detection
- Filter and count people
- Send count back to client

**AI Processing**:
- Uses Ultralytics YOLOv8 nano model
- Detects objects in frames
- Filters for person class (class_id = 0)
- Applies confidence threshold (0.5)
- Returns person count

**Configuration**:
- `--host`: Bind address (default: localhost)
- `--port`: Listen port (default: 8080)
- `--clients`: Number of clients to accept (default: 1)

### 4. **Test Scripts**

**`test_camera.py`**: 
- Standalone camera test without server
- Verifies camera connection
- Displays feed with frame counter
- Allows saving test frames

**`find_webcam_url.py`**: 
- Tests public webcam URLs
- Validates stream accessibility
- Can test multiple URLs from file

**`extract_stream_url.py`**: 
- Extracts stream URLs from webcam web pages
- Searches HTML for common stream patterns (.mjpg, rtsp://, etc.)

---

## 🛠️ Technology Stack

### Core Technologies
- **Python 3**: Main programming language
- **OpenCV (cv2)**: Computer vision and camera handling
- **Ultralytics YOLOv8**: Object detection AI model
- **NumPy**: Array operations for image data
- **Pickle**: Frame serialization for network transmission
- **Socket**: TCP/IP communication between client and server

### Dependencies (`requirements.txt`)
```
matplotlib      # Plotting (if needed for visualization)
pandas          # Data manipulation (if needed)
opencv-python   # Computer vision library
mss             # Screen capture (for extract_frames.py)
pynput          # Mouse/keyboard input (for extract_frames.py)
ultralytics     # YOLOv8 model framework
```

---

## 🚀 Usage Workflow

### **Step 1: Setup**
```bash
cd /home/aspro/SmartCityVision
source myenv/bin/activate
pip install -r requirements.txt
```

### **Step 2: Test Camera (Optional)**
```bash
myenv/bin/python3 test_camera.py --camera 0
```

### **Step 3: Start Server**
```bash
# Terminal 1
myenv/bin/python3 src/receive_socket.py
```

### **Step 4: Start Client**
```bash
# Terminal 2
myenv/bin/python3 src/send_socket.py --camera 0
```

### **Step 5: Monitor**
- Client window shows camera feed with frame counter
- Server terminal shows detection results
- Client terminal shows person count for each frame

---

## 🔍 Data Flow Details

### **Frame Transmission Protocol**

1. **Client Side**:
   ```python
   frame = camera.read_frame()  # Get frame (numpy array)
   serialized = pickle.dumps(frame)  # Serialize
   socket.sendall(serialized)  # Send frame data
   socket.sendall(b"foto")  # Send marker
   ```

2. **Server Side**:
   ```python
   data = b""
   while True:
       packet = socket.recv(4096)  # Receive chunk
       if b"foto" in packet:  # Check for marker
           index = packet.find(b"foto")
           data += packet[:index]  # Add data before marker
           break
       else:
           data += packet  # Accumulate chunks
   
   frame = pickle.loads(data)  # Deserialize frame
   ```

### **AI Detection Process**

```python
# Load model
yolo_net = YOLO("yolov8n.pt")

# Run inference
detections = yolo_net.predict(source=frame)

# Process results
person_count = 0
for detection in detections[0]:
    class_id = detection.boxes.cls.item()  # Object class
    confidence = detection.boxes.conf.item()  # Confidence score
    
    if class_id == 0 and confidence > 0.5:  # Person class with >50% confidence
        person_count += 1
```

---

## 💡 Key Design Decisions

### 1. **Frame Rate Control**
- Default 1 FPS reduces processing load
- Prevents network congestion
- Suitable for smart lighting (occupancy doesn't change rapidly)

### 2. **Frame Resizing**
- Max 1280x720 reduces memory usage
- Faster network transmission
- Faster AI inference
- Maintains sufficient resolution for person detection

### 3. **Pickle Serialization**
- Simple and efficient for numpy arrays
- Works well for local network communication
- Note: Not secure for untrusted networks (use only in trusted environments)

### 4. **YOLOv8 Nano Model**
- Lightweight model (fast inference)
- Good balance between speed and accuracy
- Suitable for real-time applications

### 5. **TCP Socket Communication**
- Reliable transmission
- Simple implementation
- Suitable for local network or trusted connections

---

## 🎯 Use Cases

1. **Smart Lighting Control**
   - Detect occupancy in rooms/areas
   - Adjust lighting based on person count
   - Energy savings through automated control

2. **Occupancy Monitoring**
   - Real-time people counting
   - Space utilization analytics
   - Capacity management

3. **Security Applications**
   - Intrusion detection
   - Unauthorized access monitoring
   - Activity logging

4. **Public Space Management**
   - Monitor public webcams
   - Crowd density analysis
   - Traffic flow monitoring

---

## ⚠️ Limitations & Considerations

### **Current Limitations**:
1. **Single Client Support**: Default configuration supports one client (can be extended)
2. **No Authentication**: Socket communication has no security layer
3. **Local Network Only**: Designed for trusted local network environments
4. **No Frame Buffering**: Frames are processed one at a time
5. **No Error Recovery**: Network disconnections may require restart

### **Security Considerations**:
- Pickle serialization is not secure for untrusted data
- No encryption on socket communication
- Should only be used in trusted network environments

### **Performance Considerations**:
- Processing speed depends on:
  - Camera FPS
  - Network bandwidth
  - Server CPU/GPU (for YOLO inference)
  - Frame resolution

---

## 🔮 Potential Enhancements

1. **Multi-Client Support**: Handle multiple cameras simultaneously
2. **GPU Acceleration**: Use GPU for faster YOLO inference
3. **Frame Buffering**: Queue frames for smoother processing
4. **Database Logging**: Store detection results and timestamps
5. **Web Dashboard**: Real-time visualization of multiple cameras
6. **Alert System**: Notifications when thresholds are exceeded
7. **Video Recording**: Save frames with detections
8. **Authentication**: Add security layer for socket communication
9. **REST API**: HTTP-based communication instead of raw sockets
10. **Edge Deployment**: Deploy on edge devices (Raspberry Pi, etc.)

---

## 📊 Performance Metrics

**Typical Performance** (with default settings):
- **Frame Rate**: 1 FPS (configurable)
- **Latency**: ~1-2 seconds (frame capture → detection → response)
- **Model Size**: YOLOv8n.pt (~6MB)
- **Memory Usage**: ~200-500MB (depending on frame size)
- **CPU Usage**: Moderate (depends on YOLO inference speed)

---

## 🎓 Summary

**SmartCityVision** is a well-structured computer vision system that:
- ✅ Captures video from multiple camera sources
- ✅ Uses AI (YOLOv8) for real-time person detection
- ✅ Provides real-time people counting
- ✅ Designed for smart city/smart lighting applications
- ✅ Modular architecture with clear separation of concerns
- ✅ Easy to extend and customize

The system demonstrates a practical implementation of edge AI for smart city applications, combining computer vision, deep learning, and network communication in a cohesive solution.

