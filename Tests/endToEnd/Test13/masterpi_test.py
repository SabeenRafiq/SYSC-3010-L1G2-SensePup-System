"""
Filename: masterpi_test.py
Author: Amelia Percival
Date: 2026, March 4th
Version: 1.0
Description: This script contains the masterpi script for Test13
"""

import sys
import os
from time import sleep
import types

# Add parent directory to the system path
sys.path.append(os.path.join(os.getcwd(), '../../..', 'RPI_src'))

from node_classes.masterpi_node import MasterPiNodeManager
from firebase_classes.firebase_connection_tables import FirebaseConnection

nodeManager = MasterPiNodeManager()
conn = FirebaseConnection()

EXP_DATA = { "isRequested" : True, "lat" : 59, "long" : 70, "timestamp" : 0 }
SETUP_SLEEP_TIME = 15 # seconds
MSG_SLEEP_TIME = 30 # seconds

### Setup
skips = 0
is_req = None
def handle_help(self, msg):
    global skips
    global is_req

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
    
    if msg["path"] == "/":
        is_req = msg["data"]["isRequested"] if "isRequested" in msg["data"] else None
        lat = msg["data"]["lat"] if "lat" in msg["data"] else None
        long = msg["data"]["long"] if "long" in msg["data"] else None
    else:
        print("No action taken")
        return

    if is_req != None and is_req:
        self.update_help(msg["data"])
        #self.send_sms()

def dummy_handler(msg):
    return

# Clear table
payload = {
    "isRequested" : False,
    "lat" : 0,
    "long" : 0,
    "timestamp" : 0
    }
conn.write_data(payload, "HelpRequested")

# Start run stream
nodeManager.handle_contact_update_event = dummy_handler
nodeManager.handle_help_event = types.MethodType(handle_help, nodeManager)
nodeManager.handle_camera_event = dummy_handler
nodeManager.handle_tof_event = dummy_handler
nodeManager.handle_run_event = dummy_handler
nodeManager.initialize_node()
# Init contact data
nodeManager._contactInfo = [{"name" : "Sabeen", "phoneNumber" : "+16134152711"}]
nodeManager.start()

### Start test
print("Test13: Send Help to MasterPi Node and do SMS")
try:
    # Wait for message to be sent
    print("Waiting for help message...")
    sleep(MSG_SLEEP_TIME)
    actual = nodeManager._helpInfo
    actual["timestamp"] = EXP_DATA["timestamp"]

    # Check that message matches expected
    assert(actual == EXP_DATA)
except AssertionError:
    print("TEST 13 FAILED")
else:
    print("TEST 13 PASSED")
finally:
    print(f"Expected: {EXP_DATA} Actual: {actual}")

### Cleanup
nodeManager.deinit_node()