"""
Frame capture module for webcam, RTSP, and HTTP/MJPEG stream support.
"""

import cv2
import numpy as np
from typing import Optional, Union
import time


class CameraCapture:
    """
    Camera capture class for handling webcam, RTSP, and HTTP/MJPEG streams.
    
    Supports:
    - Local webcam (by index: 0, 1, 2, etc.)
    - RTSP streams (rtsp://...)
    - HTTP/MJPEG streams (http://... or https://...)
    - Frame rate control
    """
    
    def __init__(self, source: Union[int, str] = 0, fps: float = 1.0, timeout: int = 10):
        """
        Initialize camera capture.
        
        Args:
            source: Camera source - webcam index (int), RTSP URL (rtsp://...), 
                   or HTTP/MJPEG URL (http://... or https://...)
            fps: Target frames per second to process (default: 1.0)
            timeout: Connection timeout in seconds for network streams (default: 10)
        """
        self.source = source
        self.fps = fps
        self.timeout = timeout
        self.cap = None
        self.last_frame_time = 0
        self.frame_interval = 1.0 / fps if fps > 0 else 0
        self.is_network_stream = isinstance(source, str) and (
            source.startswith('http://') or 
            source.startswith('https://') or 
            source.startswith('rtsp://')
        )
        
    def connect(self) -> bool:
        """
        Connect to the camera source.
        
        Returns:
            True if connection successful, False otherwise
        """
        try:
            # For network streams, set buffer size and timeout
            if self.is_network_stream:
                print(f"[INFO] Connecting to network stream: {self.source}")
                self.cap = cv2.VideoCapture(self.source, cv2.CAP_FFMPEG)
                # Set buffer size to reduce latency
                self.cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
                # Set timeout (OpenCV may not respect this, but we try)
                # Note: OpenCV doesn't have direct timeout, but we'll handle it in read_frame
            else:
                self.cap = cv2.VideoCapture(self.source)
            
            if isinstance(self.source, int):
                # For local webcam, set some properties
                self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
                self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
            
            # Try to read a frame to verify connection
            if not self.cap.isOpened():
                print(f"[ERROR] Failed to open camera source: {self.source}")
                return False
            
            # For network streams, try reading a frame to verify it works
            if self.is_network_stream:
                ret, _ = self.cap.read()
                if not ret:
                    print(f"[WARNING] Stream opened but cannot read frames. Stream may be slow or unavailable.")
                    print(f"[INFO] Will continue trying... (this is normal for some public webcams)")
                else:
                    # Reset to beginning
                    self.cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
            
            print(f"[INFO] Camera connected: {self.source}")
            if self.is_network_stream:
                print(f"[INFO] Stream type: {'HTTP/MJPEG' if 'http' in str(self.source).lower() else 'RTSP'}")
            return True
        except Exception as e:
            print(f"[ERROR] Exception while connecting to camera: {e}")
            return False
    
    def read_frame(self) -> Optional[np.ndarray]:
        """
        Read a frame from the camera.
        Implements frame rate control to avoid processing too many frames.
        For network streams, handles connection issues gracefully.
        
        Returns:
            Frame as numpy array (BGR format), or None if failed
        """
        if self.cap is None or not self.cap.isOpened():
            return None
        
        # Frame rate control
        current_time = time.time()
        if current_time - self.last_frame_time < self.frame_interval:
            return None
        
        ret, frame = self.cap.read()
        if not ret:
            # For network streams, don't spam warnings - just return None
            # The caller can handle retries
            if not self.is_network_stream:
                print("[WARNING] Failed to read frame from camera")
            return None
        
        self.last_frame_time = current_time
        return frame
    
    def get_frame(self) -> Optional[np.ndarray]:
        """
        Get the next available frame (alias for read_frame).
        
        Returns:
            Frame as numpy array, or None if not available
        """
        return self.read_frame()
    
    def release(self):
        """Release the camera resource."""
        if self.cap is not None:
            self.cap.release()
            self.cap = None
            print("[INFO] Camera released")
    
    def is_connected(self) -> bool:
        """Check if camera is connected and opened."""
        return self.cap is not None and self.cap.isOpened()
    
    def get_info(self) -> dict:
        """
        Get camera information.
        
        Returns:
            Dictionary with camera properties
        """
        if not self.is_connected():
            return {}
        
        return {
            'width': int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH)),
            'height': int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT)),
            'fps': self.cap.get(cv2.CAP_PROP_FPS),
            'source': self.source
        }
    
    def __enter__(self):
        """Context manager entry."""
        self.connect()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.release()

