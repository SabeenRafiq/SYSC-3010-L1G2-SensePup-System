"""
Filename: input.py
Author: Amelia Percival
Date: 2026, March 4th
Version: 1.0
Description: This script provides the input for Test7 which tests the Haptics Node response to start/stop
"""

import sys
import os
from time import sleep
import subprocess

# Add parent directory to the system path
git_dir = subprocess.run(["git", "rev-parse", "--git-dir"], capture_output=True, text=True)
sys.path.append(os.path.join(git_dir.stdout.strip(), '../RPI_src'))

from firebase_classes.firebase_connection_tables import FirebaseConnection

conn = FirebaseConnection()

EXP_DATA_START = True
EXP_DATA_STOP = False
SETUP_SLEEP_TIME = 5 # seconds
MSG_SLEEP_TIME = 10 # seconds

### Start Input
# Wait for Receiver Setup
sleep(SETUP_SLEEP_TIME)
print("Sending start signal")
conn.write_start_stop(EXP_DATA_START)

# Wait for first test
sleep(MSG_SLEEP_TIME)
print("Sending stop signal")
conn.write_start_stop(EXP_DATA_STOP)