#!/usr/bin/python3

# Mostly copied from https://picamera.readthedocs.io/en/release-1.13/recipes2.html
# Run this script, then point a web browser at http:<this-ip-address>:8000
# Note: needs simplejpeg to be installed (pip3 install simplejpeg).

# This version uses the software JPEG encoder, so on Pi 4 or earlier devices,
# mjpeg_server_2.py, which will use the hardware encoder, is probably better.

import io
import logging
import socket
import socketserver
from http import server
from threading import Condition, Thread

from picamera2 import Picamera2
from picamera2.encoders import JpegEncoder
from picamera2.outputs import FileOutput

from time import sleep

import sys
import os

# Add parent directory to the system path
sys.path.append(os.path.join(os.getcwd(), '..'))

from firebase_classes.firebase_connection_tables import FirebaseConnection

PAGE = """\
<html>
<head>
<title>SensePup Livestream</title>
</head>
<body>
<img src="stream.mjpg" width="640" height="480" />
</body>
</html>
"""

class StreamingOutput(io.BufferedIOBase):
    def __init__(self):
        self.frame = None
        self.condition = Condition()

    def write(self, buf):
        with self.condition:
            self.frame = buf
            self.condition.notify_all()


class StreamingHandler(server.BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == '/':
            self.send_response(301)
            self.send_header('Location', '/index.html')
            self.end_headers()
        elif self.path == '/index.html':
            content = PAGE.encode('utf-8')
            self.send_response(200)
            self.send_header('Content-Type', 'text/html')
            self.send_header('Content-Length', len(content))
            self.end_headers()
            self.wfile.write(content)
        elif self.path == '/stream.mjpg':
            self.send_response(200)
            self.send_header('Age', 0)
            self.send_header('Cache-Control', 'no-cache, private')
            self.send_header('Pragma', 'no-cache')
            self.send_header('Content-Type', 'multipart/x-mixed-replace; boundary=FRAME')
            self.end_headers()
            try:
                while True:
                    with output.condition:
                        output.condition.wait()
                        frame = output.frame
                    self.wfile.write(b'--FRAME\r\n')
                    self.send_header('Content-Type', 'image/jpeg')
                    self.send_header('Content-Length', len(frame))
                    self.end_headers()
                    self.wfile.write(frame)
                    self.wfile.write(b'\r\n')
            except Exception as e:
                logging.warning(
                    'Removed streaming client %s: %s',
                    self.client_address, str(e))
        else:
            self.send_error(404)
            self.end_headers()


class StreamingServer(socketserver.ThreadingMixIn, server.HTTPServer):
    allow_reuse_address = True
    daemon_threads = True

picam2 = Picamera2()
output = StreamingOutput()
dbConn = FirebaseConnection()
fbStreams = {}
livestreamThread = None
server = None

def start_streaming():
    global server
    picam2.configure(picam2.create_video_configuration(main={"size": (640, 480)}))

    picam2.start_recording(JpegEncoder(), FileOutput(output))

    try:
        address = ('', 8000)
        server = StreamingServer(address, StreamingHandler)
        server.serve_forever()
    finally:
        print("Stopped Camera")
        picam2.stop_recording()

def handle_run_event(msg):
    """Handle system update (start/stop) request"""
    global livestreamThread
    global server

    if msg["event"] == "put":
        print("Received data from path " + msg["path"])
        print("Received data: ")
        print(msg["data"])

        if msg["data"] == None:
            return
        
        if (msg["path"] == '/value' and msg["data"] == "start") or (msg["path"] == '/' and msg["data"]["value"] == "start"):
            if server == None:
                print("Start")
                livestreamThread = Thread(target=start_streaming)
                livestreamThread.start()
        else:
            if server != None:
                print("shutdown server")
                server.shutdown()
                server.server_close()
                server = None

def uploadIpAddress(dbConn: FirebaseConnection) -> None:
    """Uploads the Ip Address of the device to the database"""
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
    finally:
        s.close()
    
    dbConn.write_ip_address(ip)

if __name__ == "__main__":
    try:
        fbStreams["system_status"] = dbConn.create_stream("StartPause", handle_run_event)
        uploadIpAddress(dbConn)
        
        while True:
            sleep(5)
    except KeyboardInterrupt:
        print("Streaming finished")
        fbStreams["system_status"].close()

        if server != None:
            server.shutdown()
            server.server_close()
            server = None
