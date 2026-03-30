"""
Filename: masterpi_main.py
Author: Amelia Percival
Date: 2026, March 4th
Version: 1.0
Description: This script contains the main script run to perform Master Pi activities in the SensePup Project
"""
import sys
import os

# Add parent directory to the system path
sys.path.append(os.path.join(os.getcwd(), '..'))

from node_classes.masterpi_node import MasterPiNodeManager

from time import sleep

nodeManager = MasterPiNodeManager()

if __name__ == "__main__":
    try:
        nodeManager.initialize_node()
        while True:
            sleep(5)
    except KeyboardInterrupt:
        print("Master Pi Node shutting down...")
        nodeManager.deinit_node()
        
        



    