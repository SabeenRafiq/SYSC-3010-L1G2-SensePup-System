"""
Filename: masterpi_test.py
Author: Amelia Percival
Date: 2026, March 4th
Version: 1.0
Description: This script contains the masterpi script for Test9
"""

import sys
import os
from time import sleep
import types
import subprocess

# Add parent directory to the system path
git_dir = subprocess.run(["git", "rev-parse", "--git-dir"], capture_output=True, text=True)
sys.path.append(os.path.join(git_dir.stdout.strip(), '../RPI_src'))

from node_classes.masterpi_node import MasterPiNodeManager
from firebase_classes.firebase_connection_tables import FirebaseConnection
nodeManager = MasterPiNodeManager()
conn = FirebaseConnection()

EXP_DATA_START = True
EXP_DATA_STOP = False
SETUP_SLEEP_TIME = 5 # seconds
MSG_SLEEP_TIME = 10 # seconds

### Setup
skips = 0
def handle_run(self, msg):
    global skips

    if msg["event"] != "put" and msg["event"] != "patch":
        return


    print("Received data from path " + msg["path"])
    print(msg["data"])

    if skips == 0:
        print("Skipping first message")
        skips += 1
        return

    if msg["data"] == None:
        return
    
    if (msg["path"] == '/value' and msg["data"] == "start") or (msg["path"] == '/' and msg["data"]["value"] == "start"):
        self.start()
    else:
        self.stop()

def dummy_handler(msg):
    return

# Clear start/pause
payload = {
    "timestamp": 0,
    "value": "pause"
    }
conn.write_data(payload, "StartPause")

# Start run stream
nodeManager.handle_contact_update_event = dummy_handler
nodeManager.handle_help_event = dummy_handler
nodeManager.handle_camera_event = dummy_handler
nodeManager.handle_tof_event = dummy_handler
nodeManager.handle_run_event = types.MethodType(handle_run, nodeManager)
nodeManager.initialize_node()

### Start test
print("Test9: Start/Stop on MasterPi Node")
try:
    # Wait for message to be sent
    print("Waiting for start message...")
    sleep(MSG_SLEEP_TIME)
    actual = nodeManager._is_running

    # Check that message matches expected
    assert(actual == EXP_DATA_START)
except AssertionError:
    print("TEST 9.a FAILED")
else:
    print("TEST 9.a PASSED")
finally:
    print(f"Expected: {EXP_DATA_START} Actual: {actual}")

try:
    # Wait for message to be sent
    print("Waiting for stop message...")
    sleep(MSG_SLEEP_TIME)
    actual = nodeManager._is_running

    # Check that message matches expected
    assert(actual == EXP_DATA_STOP)
except AssertionError:
    print("TEST 9.b FAILED")
else:
    print("TEST 9.b PASSED")
finally:
    print(f"Expected: {EXP_DATA_STOP} Actual: {actual}")

### Cleanup
nodeManager.deinit_node()