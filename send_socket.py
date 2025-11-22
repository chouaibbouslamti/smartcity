import socket
import numpy as np
import cv2
import pickle
import sys
import os
from time import sleep
from ultralytics import YOLO

# Add parent directory to path to import camera module
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from camera.frame_capture import CameraCapture


class Client:
    def __init__(self, host='localhost', port=8080, camera_source=0, fps=1,
                 max_width=1280, max_height=720, motion_min_area=7500,
                 enable_local_detection=True, detection_conf=0.4, model_path=None):
        """
        Initialize the client.
        
        Args:
            host: Server host address
            port: Server port number
            camera_source: Camera source - webcam index (int) or RTSP URL (str)
            fps: Frames per second to process (default: 0.2 -> 1 frame every 5 seconds)
            max_width: Maximum frame width (default: 1280)
            max_height: Maximum frame height (default: 720)
        """
        self.host = host
        self.port = port
        self.camera_source = camera_source
        self.fps = fps
        self.max_width = max_width
        self.max_height = max_height
        self.camera = None
        self.prev_gray_frame = None
        self.motion_min_area = motion_min_area
        self.enable_local_detection = enable_local_detection
        self.detection_conf = detection_conf
        self.model_path = model_path or os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'yolov8n.pt')
        self.yolo_model = None
        
    def start(self):
        """Start the client and begin sending frames."""
        # Initialize camera
        self.camera = CameraCapture(source=self.camera_source, fps=self.fps)
        
        if not self.camera.connect():
            print("[ERROR] Failed to connect to camera. Exiting.")
            return
        
        # Display camera info
        cam_info = self.camera.get_info()
        print(f"[INFO] Camera Info: {cam_info}")
        
        # Connect to server
        try:
            client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            client_socket.connect((self.host, self.port))
            print(f"[INFO] Connected to server at {self.host}:{self.port}")
        except Exception as e:
            print(f"[ERROR] Failed to connect to server: {e}")
            self.camera.release()
            return
        
        # Create display window
        cv2.namedWindow('Camera Feed', cv2.WINDOW_NORMAL)
        cv2.resizeWindow('Camera Feed', 800, 600)

        if self.enable_local_detection:
            try:
                print(f"[INFO] Loading local YOLO model from {self.model_path}")
                self.yolo_model = YOLO(self.model_path)
            except Exception as exc:
                print(f"[WARNING] Failed to load YOLO model for local visualization: {exc}")
                self.enable_local_detection = False
        
        try:
            frame_count = 0
            print("[INFO] Starting frame capture and transmission...")
            print("[INFO] Press 'q' to quit")
            
            while True:
                # Read frame from camera
                frame = self.camera.read_frame()
                
                if frame is None:
                    # Skip if no frame available (due to FPS control)
                    sleep(0.1)
                    continue
                
                frame_count += 1
                
                # Resize frame if too large (to prevent memory issues)
                height, width = frame.shape[:2]
                if width > self.max_width or height > self.max_height:
                    scale = min(self.max_width / width, self.max_height / height)
                    new_width = int(width * scale)
                    new_height = int(height * scale)
                    frame = cv2.resize(frame, (new_width, new_height), interpolation=cv2.INTER_AREA)
                    if frame_count == 1:  # Only print once
                        print(f"[INFO] Resized frame from {width}x{height} to {new_width}x{new_height}")
                
                # Display frame
                display_frame = frame.copy()
                motion_boxes = self._detect_and_draw_motion(display_frame)

                if self.enable_local_detection and self.yolo_model is not None:
                    people_boxes = self._draw_people_boxes(display_frame)
                else:
                    people_boxes = []
                cv2.putText(display_frame, f"Frame: {frame_count}", (10, 30),
                           cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
                cv2.putText(display_frame, f"Moving objects: {len(motion_boxes)}", (10, 65),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 255), 2)
                if people_boxes:
                    cv2.putText(display_frame, f"Detected people (local): {len(people_boxes)}", (10, 100),
                               cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 200, 255), 2)
                cv2.imshow('Camera Feed', display_frame)
                
                # Send frame to server
                try:
                    result = pickle.dumps(frame)
                    print(f"[INFO] Sending frame {frame_count}...")
                    client_socket.sendall(result)
                    client_socket.sendall(str.encode("foto"))
                    
                    # Wait for response
                    sleep(0.5)  # Give server time to process
                    data = client_socket.recv(1024)
                    
                    if data:
                        people_counter = int(data.decode('utf8'))
                        print(f"[INFO] Frame {frame_count} - People detected: {people_counter}")
                        print("-" * 80)
                    
                except Exception as e:
                    print(f"[ERROR] Error sending/receiving data: {e}")
                    break
                
                # Check for quit key
                if cv2.waitKey(1) & 0xFF == ord('q'):
                    print("[INFO] Quit requested by user")
                    break
                    
                    
        except KeyboardInterrupt:
            print("\n[INFO] Interrupted by user")
        except Exception as e:
            print(f"[ERROR] Unexpected error: {e}")
        finally:
            # Cleanup
            cv2.destroyAllWindows()
            client_socket.close()
            self.camera.release()
            print("[INFO] Connection closed and resources released.")

    def _detect_and_draw_motion(self, frame):
        """
        Simple motion detection using frame differencing.
        Draws red rectangles around moving regions (people walking, etc).
        """
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        gray = cv2.GaussianBlur(gray, (21, 21), 0)

        if self.prev_gray_frame is None:
            self.prev_gray_frame = gray
            return []

        frame_delta = cv2.absdiff(self.prev_gray_frame, gray)
        thresh = cv2.threshold(frame_delta, 25, 255, cv2.THRESH_BINARY)[1]
        thresh = cv2.dilate(thresh, None, iterations=2)
        contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

        motion_boxes = []
        for contour in contours:
            if cv2.contourArea(contour) < self.motion_min_area:
                continue
            (x, y, w, h) = cv2.boundingRect(contour)
            motion_boxes.append((x, y, w, h))
            cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 0, 255), 2)
            cv2.putText(frame, "Movement", (x, max(25, y - 10)),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)

        self.prev_gray_frame = gray
        return motion_boxes

    def _draw_people_boxes(self, frame):
        """
        Run YOLO locally to draw boxes around detected people for visualization.
        This does not affect server-side counting.
        """
        try:
            results = self.yolo_model.predict(source=frame, conf=self.detection_conf,
                                              classes=[0], verbose=False)
        except Exception as exc:
            print(f"[WARNING] Local detection failed: {exc}")
            self.enable_local_detection = False
            return []

        boxes_drawn = []
        if results and len(results) > 0 and results[0].boxes is not None:
            for box in results[0].boxes:
                conf = float(box.conf.item())
                x1, y1, x2, y2 = map(int, box.xyxy[0].tolist())
                cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
                label = f"Person {conf:.2f}"
                cv2.putText(frame, label, (x1, max(25, y1 - 10)),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
                boxes_drawn.append((x1, y1, x2, y2))
        return boxes_drawn

# Start the client
if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description='Smart Lighting System - Client')
    parser.add_argument('--host', type=str, default='localhost',
                       help='Server host address (default: localhost)')
    parser.add_argument('--port', type=int, default=8080,
                       help='Server port (default: 8080)')
    parser.add_argument('--camera', type=str, default='0',
                       help='Camera source: webcam index (0, 1, 2...) or RTSP URL (default: 0)')
    parser.add_argument('--fps', type=float, default=0.2,
                       help='Frames per second to process (default: 0.2 -> 1 frame every 5 seconds)')
    parser.add_argument('--max-width', type=int, default=1280,
                       help='Maximum frame width (default: 1280)')
    parser.add_argument('--max-height', type=int, default=720,
                       help='Maximum frame height (default: 720)')
    parser.add_argument('--no-local-detection', action='store_true',
                       help='Disable local YOLO visualization (default: enabled)')
    parser.add_argument('--local-conf', type=float, default=0.4,
                       help='Confidence threshold for local visualization (default: 0.4)')
    parser.add_argument('--model', type=str,
                       help='Path to YOLO model for local visualization (default: ../yolov8n.pt)')
    
    args = parser.parse_args()
    
    # Convert camera source to int if it's a number, otherwise keep as string (RTSP URL)
    try:
        camera_source = int(args.camera)
    except ValueError:
        camera_source = args.camera  # Assume it's an RTSP URL
    
    client = Client(host=args.host, port=args.port, 
                   camera_source=camera_source, fps=args.fps,
                   max_width=args.max_width, max_height=args.max_height,
                   enable_local_detection=not args.no_local_detection,
                   detection_conf=args.local_conf,
                   model_path=args.model)
    client.start()
