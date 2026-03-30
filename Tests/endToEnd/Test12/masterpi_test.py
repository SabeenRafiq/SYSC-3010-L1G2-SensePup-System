"""
Filename: masterpi_test.py
Author: Amelia Percival
Date: 2026, March 4th
Version: 1.0
Description: This script contains the masterpi script for Test12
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

EXP_DATA = [{"name" : "Jill", "phoneNumber" : "6135894569"}]
SETUP_SLEEP_TIME = 15 # seconds
MSG_SLEEP_TIME = 30 # seconds

### Setup
skips = 0
def handle_contacts(self, msg):
    global skips

    print(f"Message type: {msg["event"]}")
    print("Received data from path " + msg["path"])
    print(msg["data"])

    if skips == 0:
        print("Skipping first message")
        skips += 1
        return

    if msg["data"] == None:
        print("Table deleted. No action taken")
        return
    
    if msg["path"] != "/":
        print("No action taken")
        return

    if msg["event"] == "put":
        self.update_contact_info(msg["data"])
    else: # patch event
        self.add_contact_info(msg["data"])

def dummy_handler(msg):
    return

# Clear start/pause
conn.clear_table("EmergencyContacts")
payload = {
    "randKey" : {
        "name": "",
        "phoneNumber": "0"
        }
    }
conn.write_data(payload, "EmergencyContacts")

# Start run stream
nodeManager.handle_contact_update_event = types.MethodType(handle_contacts, nodeManager)
nodeManager.handle_help_event = dummy_handler
nodeManager.handle_camera_event = dummy_handler
nodeManager.handle_tof_event = dummy_handler
nodeManager.handle_run_event = dummy_handler

nodeManager.initialize_node()
nodeManager.start()

### Start test
print("Test12: Send Contacts to MasterPi Node")
try:
    # Wait for message to be sent
    print("Waiting for contacts info message...")
    sleep(MSG_SLEEP_TIME)
    actual = nodeManager._contactInfo

    # Check that message matches expected
    assert(actual == EXP_DATA)
except AssertionError:
    print("TEST 12 FAILED")
else:
    print("TEST 12 PASSED")
finally:
    print(f"Expected: {EXP_DATA} Actual: {actual}")

### Cleanup
nodeManager.deinit_node()