# Quick Start Guide

## How to Run the Camera Test

### Step 1: Activate Virtual Environment
```bash
cd /home/aspro/SmartCityVision
source myenv/bin/activate
```

### Step 2: Install Dependencies (if not already installed)
```bash
pip install -r requirements.txt
```

### Step 3: Run the Camera Test
```bash
# IMPORTANT: Use the virtual environment's Python directly
myenv/bin/python3 test_camera.py

# Or test a specific camera
myenv/bin/python3 test_camera.py --camera 1
```

**Alternative:** If you've activated the venv, you can use:
```bash
source myenv/bin/activate
python3 test_camera.py
```

**Note:** The virtual environment must be used to access installed packages.

---

## Alternative: Run Without Virtual Environment

If you prefer to use system Python:
```bash
cd /home/aspro/SmartCityVision
python3 test_camera.py --camera 0
```

(You may need to install dependencies: `pip3 install opencv-python`)

---

## What You Should See

1. A window opens showing your camera feed
2. Frame counter in the top-left corner
3. Press **'q'** to quit
4. Press **'s'** to save a test frame

---

## Troubleshooting

### "ModuleNotFoundError: No module named 'cv2'"
**Solution:** Install dependencies:
```bash
source myenv/bin/activate
pip install opencv-python ultralytics
```

### "Failed to open camera source"
**Solution:** Try different camera indices:
```bash
python3 test_camera.py --camera 0
python3 test_camera.py --camera 1
python3 test_camera.py --camera 2
```

### "Permission denied" for camera
**Solution:** Make sure your user has access to video devices:
```bash
# Check if you're in the video group
groups
# If not, add yourself (may need sudo):
sudo usermod -a -G video $USER
# Then log out and back in
```

---

## Full System Test (After Camera Test Works)

**Terminal 1 - Server:**
```bash
cd /home/aspro/SmartCityVision
myenv/bin/python3 src/receive_socket.py --launch-dashboard
```

**Terminal 2 - Client:**
```bash
cd /home/aspro/SmartCityVision
myenv/bin/python3 src/send_socket.py --camera 0
```

**Or with activated venv:**
```bash
source myenv/bin/activate
python3 src/receive_socket.py --launch-dashboard  # Terminal 1
python3 src/send_socket.py --camera 0  # Terminal 2
```

### Optional: Custom Dashboard Port
Use `--dashboard-port 8600` if the default Streamlit port (8501) is busy.

---

## Single Command (Server + Dashboard + Client)

After installing requirements and activating the venv, you can launch everything at once:

```bash
cd /home/aspro/SmartCityVision
python run_system.py --camera http://159.130.70.206/mjpg/video.mjpg --no-local-detection --open-browser
```

Key flags:

- `--camera`: webcam index (e.g., `0`) or stream URL
- `--fps`: adjust capture frame rate (default `0.2`)
- `--dashboard-port`: change Streamlit port if needed
- `--open-browser`: automatically opens `http://host:dashboard_port`
- `Ctrl+C` stops the client, server, and dashboard together

