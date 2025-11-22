#!/usr/bin/env python3
"""
Helper to extract actual stream URLs from Skyline Webcams pages.
"""

import sys
import requests
import re
from bs4 import BeautifulSoup

def extract_stream_from_skyline(page_url):
    """
    Try to extract stream URL from Skyline Webcams page.
    """
    print(f"[INFO] Fetching page: {page_url}")
    
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        response = requests.get(page_url, headers=headers, timeout=10)
        response.raise_for_status()
        
        html = response.text
        
        # Look for common stream URL patterns
        patterns = [
            r'https?://[^\s"\'<>]+\.m3u8[^\s"\'<>]*',  # HLS streams
            r'https?://[^\s"\'<>]+\.mp4[^\s"\'<>]*',    # MP4 streams
            r'https?://[^\s"\'<>]+\.mjpg[^\s"\'<>]*',  # MJPEG
            r'https?://[^\s"\'<>]+/stream[^\s"\'<>]*', # Generic stream
            r'https?://[^\s"\'<>]+/live[^\s"\'<>]*',    # Live stream
            r'rtsp://[^\s"\'<>]+',                      # RTSP
        ]
        
        found_urls = []
        for pattern in patterns:
            matches = re.findall(pattern, html, re.IGNORECASE)
            for match in matches:
                url = match.strip().rstrip('.,;:')
                if url not in found_urls and 'skylinewebcams' in url.lower():
                    found_urls.append(url)
        
        if found_urls:
            print(f"\n[SUCCESS] Found {len(found_urls)} potential stream URL(s):\n")
            for i, url in enumerate(found_urls, 1):
                print(f"  {i}. {url}")
            return found_urls
        else:
            print("\n[WARNING] Could not find stream URL in page HTML")
            print("[INFO] Skyline Webcams uses JavaScript to load streams")
            print("[INFO] You need to use browser Developer Tools instead")
            return []
            
    except Exception as e:
        print(f"[ERROR] Failed: {e}")
        return []

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python3 extract_skyline_url.py <skyline-webcam-page-url>")
        print("\nExample:")
        print("  python3 extract_skyline_url.py \"https://www.skylinewebcams.com/en/webcam/...\"")
        sys.exit(1)
    
    url = sys.argv[1]
    extract_stream_from_skyline(url)
    
    print("\n" + "="*60)
    print("Manual Method (More Reliable):")
    print("="*60)
    print("1. Open the webcam page in your browser")
    print("2. Press F12 to open Developer Tools")
    print("3. Go to Network tab")
    print("4. Filter by 'media' or 'xhr'")
    print("5. Look for requests with URLs containing:")
    print("   - .m3u8 (HLS stream)")
    print("   - .mp4 (MP4 stream)")
    print("   - /stream or /live")
    print("6. Copy that URL and test it")

