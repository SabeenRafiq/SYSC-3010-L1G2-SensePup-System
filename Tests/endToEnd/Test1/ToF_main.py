"""
Filename: ToF_main.py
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

from node_classes.ToF_node import ToFNodeManager


SAMPLE_DATA = [120, 200, 10]


ToFNode = ToFNodeManager(None, startActive=False)

# sleep so that the master pi can init
sleep(5)
ToFNode.uploadData(SAMPLE_DATA)

