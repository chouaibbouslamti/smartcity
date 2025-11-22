# Test Commands - People Tracking Monitor

## Quick Test (Copy & Paste These Commands)

### Step 1: Navigate to project directory
```bash
cd /home/aspro/SmartCityVision
```

### Step 2: Activate virtual environment
```bash
source myenv/bin/activate
```

### Step 3: Run the people tracking monitor
```bash
python3 people_tracking_monitor.py
```

---

## Alternative: Run in One Command

```bash
cd /home/aspro/SmartCityVision && source myenv/bin/activate && python3 people_tracking_monitor.py
```

---

## Test with Different Camera

If default camera (0) doesn't work, try:

```bash
# Test with camera 1
python3 people_tracking_monitor.py --camera 1

# Test with camera 2
python3 people_tracking_monitor.py --camera 2
```

---

## Test with Custom Interval

```bash
# Test with 3-second interval (faster testing)
python3 people_tracking_monitor.py --interval 3

# Test with 10-second interval (slower)
python3 people_tracking_monitor.py --interval 10
```

---

## What to Expect

1. **Terminal Output**: 
   - Model loading messages
   - Camera connection info
   - Frame processing messages
   - CSV save confirmations

2. **Camera Window**: 
   - Live camera feed
   - Green/red boxes around detected people
   - Frame info overlay

3. **Graph Window**: 
   - Real-time graph showing people count over time

4. **CSV File**: 
   - `people_count.csv` will be created/updated

---

## To Stop

- Press **'q'** in the camera window, OR
- Press **Ctrl+C** in the terminal

---

## Troubleshooting

If you get "ModuleNotFoundError":
```bash
source myenv/bin/activate
pip install -r requirements.txt
```

If camera doesn't open:
```bash
# Try different camera indices
python3 people_tracking_monitor.py --camera 0
python3 people_tracking_monitor.py --camera 1
```

