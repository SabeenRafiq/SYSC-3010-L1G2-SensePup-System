"""
Filename: camera_main.py
Author: Michael Boucouvalas
Date: 2026, March 4th
Version: 1.0
Description: This test script tests if the system can detect changes to the start/stop
"""

import os
import sys
from time import sleep
# Add parent directory to the system path
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../..', 'RPI_src'))

from firebase_classes import firebase_connection_tables as fbct

active = False

def set_active(db_active):
    active = db_active

dbConn = fbct.FirebaseConnection()
dbConn.create_stream("StartPause", set_active)

# In this time active should be set to true
sleep(5)

assert True == active
print("The system is active")

# In this time active should be set to false
sleep(5)

assert False == active
print("The system is no longer active")

print("Test Passed")


