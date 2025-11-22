# Test Commands - Two Terminals Setup

## Terminal 1 - Server (Run First)

```bash
cd /home/aspro/SmartCityVision
source myenv/bin/activate
python3 src/receive_socket.py
```

**What you'll see:**
- Server starting message
- Waiting for client connection
- Detection results and people count

---

## Terminal 2 - Client (Run After Server)

```bash
cd /home/aspro/SmartCityVision
source myenv/bin/activate
python3 src/send_socket.py --camera 0
```

**What you'll see:**
- Camera connection info
- Camera preview window with frames
- People count from server

---

## Alternative: Using Virtual Environment Python Directly

### Terminal 1 - Server
```bash
cd /home/aspro/SmartCityVision
myenv/bin/python3 src/receive_socket.py
```

### Terminal 2 - Client
```bash
cd /home/aspro/SmartCityVision
myenv/bin/python3 src/send_socket.py --camera 0
```

---

## To Stop

- **Server**: Press `Ctrl+C` in Terminal 1
- **Client**: Press `'q'` in camera window or `Ctrl+C` in Terminal 2

---

## Troubleshooting

If camera doesn't work, try different camera index:
```bash
# Terminal 2
python3 src/send_socket.py --camera 1
```

