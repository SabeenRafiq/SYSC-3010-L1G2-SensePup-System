"""
Filename: masterpi_input.py
Author: Amelia Percival
Date: 2026, March 4th
Version: 1.0
Description: This script contains the masterpi script for Test4 which provides input
"""

import sys
import os
from time import sleep
import subprocess

# Add parent directory to the system path
git_dir = subprocess.run(["git", "rev-parse", "--git-dir"], capture_output=True, text=True)
sys.path.append(os.path.join(git_dir.stdout.strip(), '../RPI_src'))

from node_classes.masterpi_node import MasterPiNodeManager

EXP_DATA = [0.8, 0.4]
SETUP_SLEEP_TIME = 15 # seconds
MSG_SLEEP_TIME = 30 # seconds

### Setup
nodeManager = MasterPiNodeManager()

def dummy_handler(msg):
    return

nodeManager.handle_contact_update_event = dummy_handler
nodeManager.handle_help_event = dummy_handler
nodeManager.handle_run_event = dummy_handler
nodeManager.handle_camera_event = dummy_handler
nodeManager.handle_tof_event = dummy_handler

nodeManager.initialize_node()

### Start Input
# Wait for Receiver Setup
sleep(SETUP_SLEEP_TIME)
nodeManager._hapticsPattern = EXP_DATA
print("Sending input")
nodeManager.send_haptics()

### Cleanup
nodeManager.deinit_node()