"""
Filename: haptics_test.py
Author: Amelia Percival
Date: 2026, March 4th
Version: 1.0
Description: This script contains the haptics script for Test4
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

EXP_DATA = [0.8, 0.4]
SETUP_SLEEP_TIME = 15 # seconds
MSG_SLEEP_TIME = 30 # seconds

### Setup
skips = 0
def handle_haptics(msg):
    global skips

    print("Received data from path " + msg["path"])
    print(f"Received data at time {msg["data"]["timestamp"]}: ")
    print(msg["data"])

    if skips == 0:
        print("Skipping first message")
        skips += 1
        return
    
    assert(msg["event"] == "patch")

    assert(msg["data"] != None)

    assert(msg["path"] == "/")

    strength = [float(msg["data"]["hapticPatternLeft"]), float(msg["data"]["hapticPatternRight"])]
    nodeManager.haptics.play("right", strength[1])
    nodeManager.haptics.play("left", strength[0])

def dummy_handler(msg):
    return

# Clear tables
conn.clear_database()

nodeManager.initialize_node(handle_haptics, dummy_handler)
nodeManager.start() # Start haptics stream

### Start test
print("Test4: Send Haptics to Haptics Node")
try:
    # Wait for message to be sent
    print("Wait for haptics message to be sent...")
    sleep(SETUP_SLEEP_TIME + MSG_SLEEP_TIME)
    actual = nodeManager.haptics.strength

    # Check that message matches expected
    assert(actual == EXP_DATA)
except AssertionError:
    print("TEST 4 FAILED")
else:
    print("TEST 4 PASSED")
finally:
    print(f"Expected: {EXP_DATA} Actual: {actual}")

### Cleanup
nodeManager.deinit_node()