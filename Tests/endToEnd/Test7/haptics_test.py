"""
Filename: haptics_test.py
Author: Amelia Percival
Date: 2026, March 4th
Version: 1.0
Description: This script contains the haptics script for Test7
"""

import sys
import os
from time import sleep
import subprocess

# Add parent directory to the system path
git_dir = subprocess.run(["git", "rev-parse", "--git-dir"], capture_output=True, text=True)
sys.path.append(os.path.join(git_dir.stdout.strip(), '../RPI_src'))

from node_classes.haptics_node import HapticsNodeManager
from firebase_classes.firebase_connection_tables import FirebaseConnection
nodeManager = HapticsNodeManager()
conn = FirebaseConnection()

EXP_DATA_START = True
EXP_DATA_STOP = False
SETUP_SLEEP_TIME = 5 # seconds
MSG_SLEEP_TIME = 10 # seconds

### Setup
skips = 0
def handle_run(msg):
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
        nodeManager.start()
    else:
        nodeManager.stop()

def dummy_handler(msg):
    return

# Clear start/pause
payload = {
    "timestamp": 0,
    "value": "pause"
    }
conn.write_data(payload, "StartPause")

# Start run stream
nodeManager.initialize_node(dummy_handler, handle_run)

### Start test
print("Test7: Start/Stop on Haptics Node")
try:
    # Wait for message to be sent
    print("Waiting for start message...")
    sleep(MSG_SLEEP_TIME)
    actual = nodeManager._is_running

    # Check that message matches expected
    assert(actual == EXP_DATA_START)
except AssertionError:
    print("TEST 7.a FAILED")
else:
    print("TEST 7.a PASSED")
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
    print("TEST 7.b FAILED")
else:
    print("TEST 7.b PASSED")
finally:
    print(f"Expected: {EXP_DATA_STOP} Actual: {actual}")

### Cleanup
nodeManager.deinit_node()