"""
Filename: ToF_main.py
Author: Michael Boucouvalas
Date: 2026, March 4th
Version: 1.0
Description: This script contains the main script run to perform ToF sensor input in the SensePup Project
"""
import sys
import os

# Add parent directory to the system path
sys.path.append(os.path.join(os.getcwd(), '..'))
from node_classes.ToF_node import ToFNodeManager

XSHUT_1_PIN = 22
ADDRESS_1 = 0x2F

XSHUT_2_PIN = 27
ADDRESS_2 = 0x1F

XSHUT_3_PIN = 17
ADDRESS_3 = 0x29


if __name__ == '__main__':
    pinsAndAddresses = [(XSHUT_1_PIN, ADDRESS_1),(XSHUT_2_PIN, ADDRESS_2), (XSHUT_3_PIN, ADDRESS_3)]
    ToFNode = ToFNodeManager(pinsAndAddresses, startActive=False)
