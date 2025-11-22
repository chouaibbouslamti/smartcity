import socket
import pickle
import os
import sys
import csv
import signal
import subprocess
from datetime import datetime
from pathlib import Path

import numpy as np
import cv2
from ultralytics import YOLO

# Define the server class
class Server:
    def __init__(self, host='localhost', port=8080, num_clients=1,
                 csv_file='people_count.csv', launch_dashboard=False,
                 dashboard_port=8501):
        self.host = host
        self.port = port
        self.num_clients = num_clients
        self.client_sockets = []
        self.csv_file = csv_file
        self.launch_dashboard = launch_dashboard
        self.dashboard_port = dashboard_port
        self.dashboard_process = None
    
    def start(self):
        dashboard_started = self._maybe_launch_dashboard()
        # Start the server socket
        server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        server_socket.bind((self.host, self.port))
        server_socket.listen(self.num_clients)
        
        print(f"Server started, waiting for {self.num_clients} clients to connect...")
        try:
            for _ in range(self.num_clients):
                client, addr = server_socket.accept()
                self.client_sockets.append(client)
                print(f"Client {addr} connected.")

            self.collect_results()
        finally:
            server_socket.close()
            self.close_connections()
            if dashboard_started:
                self._stop_dashboard()
    
    def collect_results(self):
        yolo_net = YOLO("yolov8n.pt")
        result = []
        try:
            while True:
                for client_socket in self.client_sockets:
                    while True:
                        data = b""
                        result = None
                        while True:
                            packet = client_socket.recv(4096)
                            if str.encode("foto") in packet:
                                index = packet.find(str.encode("foto"))
                                packet = packet[:index]
                                data+=packet
                                break
                            else: 
                                data+=packet
                        try:
                            result = pickle.loads(data)
                        except:
                            client_socket.sendall(str(0).encode('utf8'))
                            continue
                        if result is not None:
                            print(f"[INFO] Client {client_socket.getpeername()} Data Received!")
                            print(f"[INFO] Evaluating the data...")
                            detections = yolo_net.predict(source=result);
                            person_count=0
                            for detection in detections[0]:
                                class_id = detection.boxes.cls.item()
                                confidence = detection.boxes.conf.item()

                                # Check if the detected object is a person (class_id 0)
                                if class_id == 0 and confidence > 0.5:
                                    person_count = person_count + 1
                            timestamp = datetime.now()
                            self.log_people_count(timestamp, person_count)
                            print(f"People Counter: {person_count} @ {timestamp.strftime('%Y-%m-%d %H:%M:%S')}\n")
                            client_socket.sendall(str(person_count).encode('utf8'))
                            break

                print("-"*80)
                
        except KeyboardInterrupt:
            self.close_connections()

    def close_connections(self):
        for client_socket in self.client_sockets:
            client_socket.close()
        print("All connections closed.")
        self.client_sockets.clear()

    def log_people_count(self, timestamp: datetime, count: int):
        """
        Append timestamp and people count to CSV.
        Creates the file with header if missing.
        """
        file_exists = os.path.exists(self.csv_file)
        try:
            with open(self.csv_file, 'a', newline='') as csvfile:
                writer = csv.writer(csvfile)
                if not file_exists:
                    writer.writerow(['date', 'people_count'])
                writer.writerow([timestamp.strftime('%Y-%m-%d %H:%M:%S'), count])
        except Exception as exc:
            print(f"[WARNING] Failed to write CSV log: {exc}")

    def _maybe_launch_dashboard(self) -> bool:
        """
        Optionally launch the Streamlit dashboard alongside the server.
        Returns True if a dashboard process was started.
        """
        if not self.launch_dashboard:
            return False

        dashboard_path = Path(__file__).resolve().parent.parent / "dashboard.py"
        if not dashboard_path.exists():
            print(f"[WARNING] Dashboard script not found at {dashboard_path}. Skipping launch.")
            return False

        cmd = [
            sys.executable,
            "-m",
            "streamlit",
            "run",
            str(dashboard_path),
            "--server.port",
            str(self.dashboard_port),
        ]
        try:
            self.dashboard_process = subprocess.Popen(
                cmd,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.STDOUT,
            )
            print(f"[INFO] Streamlit dashboard running on port {self.dashboard_port}.")
            return True
        except FileNotFoundError:
            print("[WARNING] Streamlit is not installed or not found. Run 'pip install streamlit'.")
        except Exception as exc:
            print(f"[WARNING] Failed to start dashboard: {exc}")
        return False

    def _stop_dashboard(self):
        """Terminate the Streamlit dashboard if it's running."""
        if not self.dashboard_process:
            return

        try:
            self.dashboard_process.send_signal(signal.SIGTERM)
            self.dashboard_process.wait(timeout=5)
            print("[INFO] Dashboard process stopped.")
        except subprocess.TimeoutExpired:
            self.dashboard_process.kill()
            print("[INFO] Dashboard process forcefully terminated.")
        except Exception as exc:
            print(f"[WARNING] Error stopping dashboard: {exc}")

# Start the server
if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description='Smart Lighting System - Server')
    parser.add_argument('--host', type=str, default='localhost',
                       help='Server host address (default: localhost)')
    parser.add_argument('--port', type=int, default=8080,
                       help='Server port (default: 8080, use 80 for root)')
    parser.add_argument('--clients', type=int, default=1,
                       help='Number of clients to accept (default: 1)')
    parser.add_argument('--csv', type=str, default='people_count.csv',
                       help='CSV file to append results (default: people_count.csv)')
    parser.add_argument('--launch-dashboard', action='store_true',
                        help='Launch Streamlit dashboard alongside server')
    parser.add_argument('--dashboard-port', type=int, default=8501,
                        help='Port for Streamlit dashboard (default: 8501)')
    
    args = parser.parse_args()
    
    server = Server(
        host=args.host,
        port=args.port,
        num_clients=args.clients,
        csv_file=args.csv,
        launch_dashboard=args.launch_dashboard,
        dashboard_port=args.dashboard_port,
    )
    server.start()
