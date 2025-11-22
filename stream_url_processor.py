#!/usr/bin/env python3
"""
Helper script to extract stream URLs from webcam pages.
This helps find the actual video stream URL from webcam websites.
"""

import sys
import re
import requests
from urllib.parse import urlparse, urljoin

def find_stream_urls_in_html(html_content, base_url):
    """
    Search for common stream URL patterns in HTML.
    
    Returns list of potential stream URLs.
    """
    urls = []
    
    # Common patterns for stream URLs
    patterns = [
        r'http[s]?://[^\s"\'<>]+\.mjpg[^\s"\'<>]*',
        r'http[s]?://[^\s"\'<>]+\.mjpeg[^\s"\'<>]*',
        r'http[s]?://[^\s"\'<>]+/video\.mjpg[^\s"\'<>]*',
        r'http[s]?://[^\s"\'<>]+/axis-cgi/mjpg/video\.cgi[^\s"\'<>]*',
        r'http[s]?://[^\s"\'<>]+/mjpg/video\.mjpg[^\s"\'<>]*',
        r'rtsp://[^\s"\'<>]+',
        r'http[s]?://[^\s"\'<>]+/stream[^\s"\'<>]*',
        r'http[s]?://[^\s"\'<>]+/live[^\s"\'<>]*',
    ]
    
    for pattern in patterns:
        matches = re.findall(pattern, html_content, re.IGNORECASE)
        for match in matches:
            # Clean up the URL
            url = match.strip().rstrip('.,;:')
            if url not in urls:
                urls.append(url)
    
    return urls

def extract_from_page(url):
    """
    Try to extract stream URLs from a webcam page.
    """
    print(f"[INFO] Fetching page: {url}")
    
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        
        print(f"[INFO] Page fetched successfully")
        print(f"[INFO] Searching for stream URLs...")
        
        urls = find_stream_urls_in_html(response.text, url)
        
        if urls:
            print(f"\n[SUCCESS] Found {len(urls)} potential stream URL(s):\n")
            for i, stream_url in enumerate(urls, 1):
                print(f"  {i}. {stream_url}")
            
            print(f"\n[INFO] Test these URLs with:")
            print(f"  myenv/bin/python3 find_webcam_url.py \"<URL>\"")
            
            return urls
        else:
            print(f"\n[WARNING] No obvious stream URLs found in page HTML")
            print(f"[INFO] The page may use JavaScript to load streams")
            print(f"[INFO] Try using browser Developer Tools (F12) → Network tab instead")
            return []
            
    except requests.exceptions.RequestException as e:
        print(f"[ERROR] Failed to fetch page: {e}")
        return []

def main():
    if len(sys.argv) < 2:
        print("Usage: python3 extract_stream_url.py <webcam_page_url>")
        print("\nExample:")
        print("  python3 extract_stream_url.py https://www.earthcam.com/usa/newyork/timessquare/")
        print("\nNote: This script tries to find stream URLs in the page HTML.")
        print("For JavaScript-loaded streams, use browser Developer Tools instead.")
        sys.exit(1)
    
    page_url = sys.argv[1]
    print("=" * 60)
    print("Stream URL Extractor")
    print("=" * 60)
    print()
    
    urls = extract_from_page(page_url)
    
    if not urls:
        print("\n" + "=" * 60)
        print("Alternative Method:")
        print("=" * 60)
        print("1. Open the webcam page in your browser")
        print("2. Press F12 to open Developer Tools")
        print("3. Go to Network tab")
        print("4. Filter by 'img' or 'media'")
        print("5. Look for URLs ending in .mjpg, .mjpeg, or containing 'video'")
        print("6. Copy those URLs and test them")

if __name__ == "__main__":
    main()

