#!/usr/bin/env python3
"""
People Counting Project with YOLOv8
Tracks and counts people in real-time, saves analytics to CSV, and displays visual feedback.
"""

import sys
import os
import cv2
import pandas as pd
from datetime import datetime
from ultralytics import YOLO
import argparse
import time

# Add src to path to import camera module
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))
from camera.frame_capture import CameraCapture


class PeopleCounter:
    def __init__(self, camera_source=0, interval=5.0, model_path="yolov8n.pt", 
                 csv_file="people_count.csv", confidence_threshold=0.5):
        """
        Initialize the people counter.
        
        Args:
            camera_source: Camera source (webcam index or URL)
            interval: Time interval between captures in seconds (default: 5.0)
            model_path: Path to YOLOv8 model file
            csv_file: Output CSV filename
            confidence_threshold: Minimum confidence for object detection
        """
        self.camera_source = camera_source
        self.interval = interval
        self.model_path = model_path
        self.csv_file = csv_file
        self.confidence_threshold = confidence_threshold
        
        # Define object classes to track (0: person, 2: car, 5: bus, 7: truck)
        self.tracked_classes = {
            0: {'name': 'person', 'color': (0, 255, 0), 'count': 0},  # Green
            2: {'name': 'car', 'color': (0, 165, 255), 'count': 0},   # Orange
            5: {'name': 'bus', 'color': (255, 0, 0), 'count': 0},     # Blue
            7: {'name': 'truck', 'color': (0, 0, 255), 'count': 0}    # Red
        }
        
        # Initialize camera
        self.camera = None
        
        # Initialize YOLO model
        print(f"[INFO] Loading YOLOv8 model from {model_path}...")
        self.model = YOLO(model_path)
        print("[INFO] Model loaded successfully!")
        
        # Data storage
        self.timestamps = []
        self.object_counts = {class_id: [] for class_id in self.tracked_classes}
        self.current_counts = {class_id: 0 for class_id in self.tracked_classes}
        
        # Load existing CSV if it exists
        self.load_existing_data()
        
    def load_existing_data(self):
        """Load existing data from CSV file if it exists."""
        if os.path.exists(self.csv_file):
            try:
                df = pd.read_csv(self.csv_file)
                if 'timestamp' in df.columns:
                    self.timestamps = pd.to_datetime(df['timestamp']).tolist()
                    for class_id in self.tracked_classes:
                        class_name = self.tracked_classes[class_id]['name']
                        if class_name in df.columns:
                            self.object_counts[class_id] = df[class_name].tolist()
                    print(f"[INFO] Loaded {len(self.timestamps)} existing records from {self.csv_file}")
            except Exception as e:
                print(f"[WARNING] Could not load existing CSV: {e}")
                self.timestamps = []
                for class_id in self.tracked_classes:
                    self.object_counts[class_id] = []
        else:
            print(f"[INFO] Creating new CSV file: {self.csv_file}")
    
    
    
    
    def detect_and_track_objects(self, frame):
        """
        Detect and track multiple object types in a frame using YOLOv8.
        
        Args:
            frame: Input frame (numpy array)
        
        Returns:
            tuple: (object_counts, annotated_frame, tracked_objects)
        """
        # Run YOLOv8 tracking for all tracked classes
        results = self.model.track(
            source=frame, 
            persist=True, 
            conf=self.confidence_threshold,
            classes=list(self.tracked_classes.keys()),
            verbose=False
        )
        
        annotated_frame = frame.copy()
        tracked_objects = {class_id: [] for class_id in self.tracked_classes}
        object_counts = {class_id: 0 for class_id in self.tracked_classes}
        
        if results and len(results) > 0:
            result = results[0]
            
            if result.boxes is not None and len(result.boxes) > 0:
                boxes = result.boxes
                
                for i in range(len(boxes)):
                    class_id = int(boxes.cls[i].item())
                    if class_id not in self.tracked_classes:
                        continue
                        
                    confidence = float(boxes.conf[i].item())
                    if confidence < self.confidence_threshold:
                        continue
                    
                    # Get bounding box
                    box = boxes.xyxy[i].cpu().numpy()
                    x1, y1, x2, y2 = map(int, box)
                    
                    # Get track ID if available
                    track_id = int(boxes.id[i].item()) if boxes.id is not None else None
                    
                    # Update count and store object info
                    object_counts[class_id] += 1
                    
                    # Get class info
                    class_info = self.tracked_classes[class_id]
                    
                    # Draw bounding box and label
                    self._draw_object_box(annotated_frame, x1, y1, x2, y2, class_info, track_id, confidence)
                    
                    tracked_objects[class_id].append({
                        'track_id': track_id,
                        'confidence': confidence,
                        'bbox': (x1, y1, x2, y2)
                    })
        
        return object_counts, annotated_frame, tracked_objects
    
    def _draw_object_box(self, frame, x1, y1, x2, y2, class_info, track_id, confidence):
        """Helper method to draw bounding box and label for an object."""
        # Draw bounding box
        box_color = class_info['color']
        box_thickness = 2
        cv2.rectangle(frame, (x1, y1), (x2, y2), box_color, box_thickness)
        
        # Create label
        label = f"{class_info['name'].title()}"
        if track_id is not None:
            label += f" ID:{track_id}"
        label += f" {confidence:.2f}"
        
        # Draw label background
        (text_width, text_height), _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.6, 2)
        label_y = max(y1 - text_height - 5, 0)
        cv2.rectangle(frame, 
                     (x1, label_y), 
                     (x1 + text_width + 10, y1), 
                     box_color, -1)
        
        # Draw text
        cv2.putText(frame, label, (x1 + 5, y1 - 3),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
    
    def save_to_csv(self, timestamp, object_counts):
        """Save timestamp and object counts to CSV file."""
        # Update current counts
        for class_id, count in object_counts.items():
            self.object_counts[class_id].append(count)
        self.timestamps.append(timestamp)
        
        # Prepare data for DataFrame
        data = {'timestamp': [ts.strftime('%Y-%m-%d %H:%M:%S') for ts in self.timestamps]}
        
        # Add each object type's count to the data
        for class_id in self.tracked_classes:
            class_name = self.tracked_classes[class_id]['name']
            data[class_name] = self.object_counts[class_id]
        
        # Create and save DataFrame
        df = pd.DataFrame(data)
        df.to_csv(self.csv_file, index=False)
        
        # Print status
        count_str = ", ".join([f"{self.tracked_classes[class_id]['name']}:{count}" 
                             for class_id, count in object_counts.items()])
        print(f"[INFO] Saved to CSV: {timestamp.strftime('%Y-%m-%d %H:%M:%S')} - {count_str}")
    
    def run(self):
        """Main execution loop."""
        print("=" * 80)
        print("People Counting Project - YOLOv8")
        print("=" * 80)
        print(f"[INFO] Camera source: {self.camera_source}")
        print(f"[INFO] Capture interval: {self.interval} seconds")
        print("[INFO] Tracking objects:", ", ".join([info['name'] for info in self.tracked_classes.values()]))
        print(f"[INFO] CSV file: {self.csv_file}")
        print(f"[INFO] Press 'q' to quit")
        print("=" * 80)
        
        # Initialize camera
        try:
            # Calculate FPS based on interval (1 frame per interval)
            fps = 1.0 / self.interval if self.interval > 0 else 0.2
            self.camera = CameraCapture(source=self.camera_source, fps=fps)
            
            if not self.camera.connect():
                print(f"[ERROR] Failed to connect to camera source: {self.camera_source}")
                return
            
            # Display camera info
            cam_info = self.camera.get_info()
            print(f"[INFO] Camera Info: {cam_info}")
            
        except Exception as e:
            print(f"[ERROR] Failed to initialize camera: {e}")
            return
        
        # Create display window
        cv2.namedWindow('People Tracking Monitor', cv2.WINDOW_NORMAL)
        cv2.resizeWindow('People Tracking Monitor', 1280, 720)
        
        # Start animation for graph
        ani = FuncAnimation(self.fig, self.update_graph, interval=1000, blit=True)
        plt.show(block=False)
        
        try:
            frame_count = 0
            last_capture_time = time.time()
            
            print(f"\n[INFO] Starting monitoring... (capturing every {self.interval} seconds)")
            print("[INFO] Graph window will update in real-time\n")
            
            while True:
                current_time = time.time()
                
                # Check if it's time to capture a frame
                if current_time - last_capture_time >= self.interval:
                    # Read frame
                    break
                
                if frame is not None:
                    frame_count += 1
                    timestamp = datetime.now()
                    
                    print(f"[INFO] Frame {frame_count} - Processing at {timestamp.strftime('%Y-%m-%d %H:%M:%S')}...")
                    
                    # Detect and track objects
                    object_counts, annotated_frame, _ = self.detect_and_track_objects(frame)
                    
                    # Save to CSV at specified interval
                    if (timestamp - last_save_time).total_seconds() >= self.interval:
                        self.save_to_csv(timestamp, object_counts)
                        last_save_time = timestamp
                        
                        # Update current counts for display
                        for class_id, count in object_counts.items():
                            self.current_counts[class_id] = count
                    
                    # Add info overlay to frame
                    info_text = [
                        f"Frame: {frame_count}",
                        f"Time: {timestamp.strftime('%H:%M:%S')}",
                    ]
                    
                    y_offset = 30
                    for i, text in enumerate(info_text):
                        cv2.putText(annotated_frame, text, (10, y_offset + i * 25),
                                  cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
                    
                    # Display object counts on frame
                    y_offset = 30
                    for class_id, class_info in self.tracked_classes.items():
                        count = self.current_counts[class_id]
                        text = f"{class_info['name'].title()}: {count}"
                        cv2.putText(annotated_frame, text, (10, y_offset), 
                                   cv2.FONT_HERSHEY_SIMPLEX, 0.8, class_info['color'], 2)
                        y_offset += 30
                    
                    # Display the resulting frame with detections
                    cv2.imshow('People Counting Project', annotated_frame)
                    
                    print(f"[INFO] Detected {', '.join([f'{self.tracked_classes[class_id]['name']}:{count}' for class_id, count in object_counts.items()])}\n")
                    print("-" * 80)
                    
                    last_capture_time = current_time
                else:
                    print("[WARNING] Failed to read frame, retrying...")
                    time.sleep(0.5)
            
            # Check for quit
            if cv2.waitKey(1) & 0xFF == ord('q'):
                print("\n[INFO] Quit requested by user")
                break
            
            # Small sleep to prevent CPU spinning
            time.sleep(0.1)
            
    except KeyboardInterrupt:
        print("\n[INFO] Interrupted by user")
    except Exception as e:
        print(f"\n[ERROR] Unexpected error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        # Cleanup
        print("\n[INFO] Cleaning up...")
        cv2.destroyAllWindows()
        if self.camera:
            self.camera.release()
        
        # Final save
        if len(self.timestamps) > 0:
            print(f"[INFO] Final data saved to {self.csv_file}")
            print(f"[INFO] Total frames processed: {len(self.timestamps)}")
        
        print("[INFO] People counting completed.")


def main():
    parser = argparse.ArgumentParser(description='People Counting Project with YOLOv8')
    parser.add_argument('--camera', type=str, default='0',
                        help='Camera source (webcam index or URL)')
    parser.add_argument('--interval', type=float, default=5.0,
                        help='Time interval between captures in seconds (default: 5.0)')
    parser.add_argument('--model', type=str, default='yolov8n.pt',
                        help='Path to YOLOv8 model file')
    parser.add_argument('--csv', type=str, default='people_count.csv',
                        help='Output CSV filename')
    parser.add_argument('--confidence', type=float, default=0.5,
                        help='Minimum confidence threshold for detection (0-1)')
    
    args = parser.parse_args()
    
    # Convert camera source to int if it's a number (webcam index)
    try:
        camera_source = int(args.camera)
    except ValueError:
        camera_source = args.camera  # It's a URL or file path
    
    # Create and run the people counter
    counter = PeopleCounter(
        camera_source=camera_source,
        interval=args.interval,
        model_path=args.model,
        csv_file=args.csv,
        confidence_threshold=args.confidence
    )
    
    try:
        counter.run()
    except KeyboardInterrupt:
        print("\n[INFO] Stopping the people counter...")
    finally:
        cv2.destroyAllWindows()
        if hasattr(counter, 'camera') and counter.camera is not None:
            counter.camera.release()
        print("[INFO] Cleanup complete.")


if __name__ == "__main__":
    main()
