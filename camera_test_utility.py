#!/usr/bin/env python3
"""
Simple test script to verify camera capture is working.
This tests the camera module without needing the server.
"""

import sys
import os
import cv2

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))
from camera.frame_capture import CameraCapture


def test_camera(camera_index=0):
    """Test camera capture functionality."""
    print(f"[TEST] Testing camera index: {camera_index}")
    print("[TEST] Press 'q' to quit, 's' to save a frame")
    
    try:
        with CameraCapture(source=camera_index, fps=2.0) as camera:
            if not camera.is_connected():
                print(f"[ERROR] Failed to connect to camera {camera_index}")
                print("[INFO] Try a different camera index (0, 1, 2...)")
                return False
            
            # Display camera info
            info = camera.get_info()
            print(f"[INFO] Camera Info: {info}")
            print("[INFO] Camera is working! You should see a window with the camera feed.")
            
            frame_count = 0
            while True:
                frame = camera.read_frame()
                
                if frame is not None:
                    frame_count += 1
                    
                    # Add text overlay
                    display_frame = frame.copy()
                    cv2.putText(display_frame, f"Frame: {frame_count}", (10, 30),
                               cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
                    cv2.putText(display_frame, "Press 'q' to quit, 's' to save", (10, 70),
                               cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
                    
                    cv2.imshow('Camera Test', display_frame)
                    
                    key = cv2.waitKey(1) & 0xFF
                    if key == ord('q'):
                        break
                    elif key == ord('s'):
                        filename = f"test_frame_{frame_count}.jpg"
                        cv2.imwrite(filename, frame)
                        print(f"[INFO] Frame saved as {filename}")
            
            print(f"[SUCCESS] Test completed! Processed {frame_count} frames.")
            return True
            
    except KeyboardInterrupt:
        print("\n[INFO] Test interrupted by user")
        return False
    except Exception as e:
        print(f"[ERROR] Test failed: {e}")
        return False
    finally:
        cv2.destroyAllWindows()


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description='Test camera capture')
    parser.add_argument('--camera', type=int, default=0,
                       help='Camera index to test (default: 0)')
    
    args = parser.parse_args()
    
    print("=" * 60)
    print("Smart Lighting System - Camera Test")
    print("=" * 60)
    
    success = test_camera(args.camera)
    
    if success:
        print("\n[SUCCESS] Camera test passed! You can now run the full system.")
        print("\nNext steps:")
        print("1. Terminal 1: python src/receive_socket.py")
        print("2. Terminal 2: python src/send_socket.py --camera", args.camera)
    else:
        print("\n[FAILED] Camera test failed. Please check:")
        print("- Is the camera connected?")
        print("- Try different camera indices: --camera 0, --camera 1, etc.")
        print("- Check camera permissions")

