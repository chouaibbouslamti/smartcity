#!/bin/bash
# Quick test script for public webcams

echo "=========================================="
echo "Public Webcam Test Script"
echo "=========================================="
echo ""

if [ -z "$1" ]; then
    echo "Usage: $0 <webcam_url>"
    echo ""
    echo "Example:"
    echo "  $0 \"http://example.com/video.mjpg\""
    echo ""
    echo "To find webcam URLs, visit:"
    echo "  - http://www.insecam.org/"
    echo "  - https://www.earthcam.com/"
    echo "  - https://www.skylinewebcams.com/"
    exit 1
fi

URL="$1"
echo "Testing URL: $URL"
echo ""

# Test 1: Check if URL is accessible
echo "[1/3] Testing URL accessibility..."
myenv/bin/python3 find_webcam_url.py "$URL"

if [ $? -eq 0 ]; then
    echo ""
    echo "[2/3] Testing camera display (press 'q' to quit)..."
    myenv/bin/python3 test_camera.py --camera "$URL"
    
    if [ $? -eq 0 ]; then
        echo ""
        echo "[SUCCESS] URL is working!"
        echo ""
        echo "To use with full system:"
        echo "  Terminal 1: myenv/bin/python3 src/receive_socket.py"
        echo "  Terminal 2: myenv/bin/python3 src/send_socket.py --camera \"$URL\""
    fi
else
    echo ""
    echo "[FAILED] URL test failed. Please check:"
    echo "  - Is the URL correct?"
    echo "  - Is the webcam still online?"
    echo "  - Try a different webcam URL"
fi
