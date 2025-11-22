#!/usr/bin/env python3
"""
Helper script to find and test public webcam URLs.
This script helps you discover working webcam stream URLs.
"""

import sys
import os
import cv2
import argparse

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))
from camera.frame_capture import CameraCapture


def test_url(url, timeout=10, max_attempts=5):
    """
    Test if a webcam URL is accessible and working.
    
    Args:
        url: Webcam URL to test
        timeout: Timeout in seconds
        max_attempts: Maximum number of frame read attempts
    
    Returns:
        True if URL works, False otherwise
    """
    print(f"\n{'='*60}")
    print(f"Testing URL: {url}")
    print(f"{'='*60}")
    
    try:
        camera = CameraCapture(source=url, fps=1.0, timeout=timeout)
        
        print("[INFO] Attempting to connect...")
        if not camera.connect():
            print("[FAIL] Failed to connect to stream")
            return False
        
        print("[INFO] Connected! Attempting to read frames...")
        
        # Try to read a few frames
        frames_received = 0
        for attempt in range(max_attempts):
            frame = camera.read_frame()
            if frame is not None:
                frames_received += 1
                print(f"[SUCCESS] Frame {frames_received} received! Size: {frame.shape}")
                if frames_received >= 2:
                    break
            else:
                print(f"[INFO] Attempt {attempt + 1}/{max_attempts}: No frame yet (this is normal for slow streams)...")
                import time
                time.sleep(2)
        
        camera.release()
        
        if frames_received > 0:
            print(f"\n[SUCCESS] ✓ URL is working! Received {frames_received} frame(s)")
            print(f"[INFO] You can use this URL with:")
            print(f"  myenv/bin/python3 src/send_socket.py --camera \"{url}\"")
            return True
        else:
            print(f"\n[WARNING] Connected but no frames received after {max_attempts} attempts")
            print("[INFO] Stream may be slow or unavailable. Try again later.")
            return False
            
    except Exception as e:
        print(f"\n[ERROR] Exception occurred: {e}")
        return False


def main():
    parser = argparse.ArgumentParser(
        description='Test public webcam URLs for the Smart Lighting System',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Test a single URL
  python3 find_webcam_url.py "http://example.com/video.mjpg"
  
  # Test multiple URLs from a file
  python3 find_webcam_url.py --file urls.txt
  
  # Test with custom timeout
  python3 find_webcam_url.py "http://example.com/video.mjpg" --timeout 15
        """
    )
    
    parser.add_argument('url', nargs='?', type=str,
                       help='Webcam URL to test (http://, https://, or rtsp://)')
    parser.add_argument('--file', type=str,
                       help='File containing URLs to test (one per line)')
    parser.add_argument('--timeout', type=int, default=10,
                       help='Connection timeout in seconds (default: 10)')
    parser.add_argument('--attempts', type=int, default=5,
                       help='Maximum frame read attempts (default: 5)')
    
    args = parser.parse_args()
    
    if not args.url and not args.file:
        parser.print_help()
        print("\n[ERROR] Please provide either a URL or a file with URLs")
        return
    
    if args.url:
        # Test single URL
        test_url(args.url, timeout=args.timeout, max_attempts=args.attempts)
    elif args.file:
        # Test URLs from file
        if not os.path.exists(args.file):
            print(f"[ERROR] File not found: {args.file}")
            return
        
        print(f"[INFO] Reading URLs from: {args.file}")
        with open(args.file, 'r') as f:
            urls = [line.strip() for line in f if line.strip() and not line.startswith('#')]
        
        print(f"[INFO] Found {len(urls)} URL(s) to test\n")
        
        working_urls = []
        for url in urls:
            if test_url(url, timeout=args.timeout, max_attempts=args.attempts):
                working_urls.append(url)
        
        print(f"\n{'='*60}")
        print(f"Summary: {len(working_urls)}/{len(urls)} URLs are working")
        print(f"{'='*60}")
        
        if working_urls:
            print("\nWorking URLs:")
            for url in working_urls:
                print(f"  ✓ {url}")


if __name__ == "__main__":
    main()

