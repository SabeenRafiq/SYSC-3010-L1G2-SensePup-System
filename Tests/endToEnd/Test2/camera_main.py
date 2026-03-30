"""
Filename: master_main.py
Author: Michael Boucouvalas
Date: 2026, March 4th
Version: 1.0
Description: This test script tests for communication to the master pi
"""

import os
import sys
from time import sleep
# Add parent directory to the system path
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../..', 'RPI_src'))

from firebase_classes import firebase_connection_tables as fbct


SAMPLE_DATA = True
dbConn = fbct.FirebaseConnection()

dbConn.write_camera_data(SAMPLE_DATA)