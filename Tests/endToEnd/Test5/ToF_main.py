"""
Filename: ToF_main.py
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

from node_classes.ToF_node import ToFNodeManager

ToFNode = ToFNodeManager(None, startActive=False)
# In this time active should be set to true
sleep(5)

assert True == ToFNode.get_active()
print("The system is active")

# In this time active should be set to false
sleep(5)

assert False == ToFNode.get_active()
print("The system is no longer active")

print("Test Passed")


