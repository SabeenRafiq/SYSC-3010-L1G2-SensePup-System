"""
Filename: input.py
Author: Amelia Percival
Date: 2026, March 4th
Version: 1.0
Description: This script provides the input for Test12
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

EXP_DATA = {"name" : "Jill", "phoneNumber" : "6135894569"}
SETUP_SLEEP_TIME = 15 # seconds
MSG_SLEEP_TIME = 30 # seconds

### Start Input
# Wait for Receiver Setup
sleep(SETUP_SLEEP_TIME)
payload = {}
payload["dagjrijhrh"] = EXP_DATA
print("Sending input")
conn.write_data(payload, "EmergencyContacts")