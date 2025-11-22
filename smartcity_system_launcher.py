"""
One-command launcher for SmartCityVision server, dashboard, and client.
"""

from __future__ import annotations

import argparse
import signal
import subprocess
import sys
import time
import webbrowser
from pathlib import Path
from typing import List, Optional

PROJECT_ROOT = Path(__file__).resolve().parent
SERVER_PATH = PROJECT_ROOT / "src" / "receive_socket.py"
CLIENT_PATH = PROJECT_ROOT / "src" / "send_socket.py"


def build_server_command(args) -> List[str]:
    cmd = [
        sys.executable,
        str(SERVER_PATH),
        "--host",
        args.server_host,
        "--port",
        str(args.server_port),
        "--clients",
        str(args.clients),
        "--csv",
        args.csv,
        "--dashboard-port",
        str(args.dashboard_port),
        "--launch-dashboard",
    ]
    return cmd


def build_client_command(args) -> List[str]:
    cmd = [
        sys.executable,
        str(CLIENT_PATH),
        "--host",
        args.server_host,
        "--port",
        str(args.server_port),
        "--camera",
        args.camera,
        "--fps",
        str(args.fps),
        "--max-width",
        str(args.max_width),
        "--max-height",
        str(args.max_height),
    ]

    if args.no_local_detection:
        cmd.append("--no-local-detection")
    else:
        cmd.extend(["--local-conf", str(args.local_conf)])

    if args.model:
        cmd.extend(["--model", args.model])

    return cmd


def terminate_process(proc: Optional[subprocess.Popen], name: str) -> None:
    if proc is None or proc.poll() is not None:
        return

    print(f"[INFO] Stopping {name}...")
    try:
        proc.send_signal(signal.SIGINT)
        proc.wait(timeout=5)
    except subprocess.TimeoutExpired:
        proc.kill()
    except Exception as exc:
        print(f"[WARNING] Failed to stop {name}: {exc}")


def main():
    parser = argparse.ArgumentParser(
        description="Launch SmartCityVision server, dashboard, and client together."
    )
    parser.add_argument("--server-host", type=str, default="127.0.0.1",
                        help="Server host (default: 127.0.0.1)")
    parser.add_argument("--server-port", type=int, default=8080,
                        help="Server/client port (default: 8080)")
    parser.add_argument("--clients", type=int, default=1,
                        help="Number of clients for server (default: 1)")
    parser.add_argument("--csv", type=str, default="people_count.csv",
                        help="CSV file for logging (default: people_count.csv)")
    parser.add_argument("--dashboard-port", type=int, default=8501,
                        help="Dashboard port (default: 8501)")
    parser.add_argument("--camera", type=str, default="0",
                        help="Camera source for client (default: 0)")
    parser.add_argument("--fps", type=float, default=0.2,
                        help="Client FPS (default: 0.2)")
    parser.add_argument("--max-width", type=int, default=1280,
                        help="Max frame width (default: 1280)")
    parser.add_argument("--max-height", type=int, default=720,
                        help="Max frame height (default: 720)")
    parser.add_argument("--no-local-detection", action="store_true",
                        help="Disable local YOLO visualization in client")
    parser.add_argument("--local-conf", type=float, default=0.4,
                        help="Local YOLO confidence threshold (default: 0.4)")
    parser.add_argument("--model", type=str,
                        help="Path to YOLO model for client visualization")
    parser.add_argument("--startup-delay", type=float, default=5.0,
                        help="Seconds to wait before starting client (default: 5)")
    parser.add_argument("--open-browser", action="store_true",
                        help="Automatically open dashboard URL in default browser")

    args = parser.parse_args()

    server_cmd = build_server_command(args)
    client_cmd = build_client_command(args)

    dashboard_url = f"http://{args.server_host}:{args.dashboard_port}"
    print("[INFO] Launching server & dashboard:")
    print(" ", " ".join(server_cmd))
    server_proc = subprocess.Popen(server_cmd)

    try:
        time.sleep(args.startup_delay)
        if args.open_browser:
            print(f"[INFO] Opening dashboard at {dashboard_url}")
            webbrowser.open(dashboard_url)
        print("[INFO] Launching client:")
        print(" ", " ".join(client_cmd))
        client_proc = subprocess.Popen(client_cmd)

        while True:
            server_ret = server_proc.poll()
            client_ret = client_proc.poll()

            if client_ret is not None:
                print(f"[INFO] Client exited with code {client_ret}")
                break
            if server_ret is not None:
                print(f"[WARNING] Server exited with code {server_ret}. Stopping client.")
                break
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n[INFO] Interrupt received. Shutting down...")
    finally:
        terminate_process(client_proc if 'client_proc' in locals() else None, "client")
        terminate_process(server_proc, "server/dashboard")


if __name__ == "__main__":
    main()

