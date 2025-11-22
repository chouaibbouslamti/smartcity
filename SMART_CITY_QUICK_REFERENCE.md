# Quick Reference - People Tracking Monitor

## ✅ Features Implemented

1. **Square/Rectangular Bounding Boxes** - Thick, visible boxes around detected people
2. **5-Second Frame Capture** - Captures frames every 5 seconds (default)
3. **CSV Data Storage** - Saves timestamp and people count to CSV file

## 🚀 Quick Start

```bash
# Activate virtual environment
cd /home/aspro/SmartCityVision
source myenv/bin/activate

# Run with default settings (webcam 0, 5-second interval)
python3 people_tracking_monitor.py
```

## 📋 What You'll See

### Camera Preview Window
- **Green boxes** = Tracked people (with Track ID)
- **Red boxes** = New detections
- **Labels** = Person ID and confidence score
- **Info overlay** = Frame number, time, people count

### CSV File (`people_count.csv`)
```csv
date,people_count
2024-01-15 14:30:00,3
2024-01-15 14:30:05,2
2024-01-15 14:30:10,4
```

### Real-time Graph
- Shows people count over time
- Updates automatically
- X-axis: Time
- Y-axis: Elements (People Count)

## 🎯 Customization

```bash
# Different camera
python3 people_tracking_monitor.py --camera 1

# Different interval (still 5 seconds by default)
python3 people_tracking_monitor.py --interval 5

# Custom CSV filename
python3 people_tracking_monitor.py --csv "my_data.csv"
```

## ⌨️ Controls

- Press **'q'** in camera window to quit
- Press **Ctrl+C** in terminal to quit
- Data is saved automatically after each capture

## 📊 Output Files

- `people_count.csv` - Timestamp and people count data
- Graph window - Real-time visualization

