"""
Filename: ToFTest.py
Author: Michael Boucouvalas
Date: 2026, March 16th
Version: 1.0
Description: This test script tests the ability to read distances for the ToF Sensors
"""
import os
import sys
from time import sleep
from smbus2 import SMBus
# Add parent directory to the system path
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../..', 'RPI_src'))

from node_classes.ToF_node import ToFNodeManager

XSHUT_1_PIN = 22
ADDRESS_1 = 0x2F

XSHUT_2_PIN = 27
ADDRESS_2 = 0x1F

XSHUT_3_PIN = 17
ADDRESS_3 = 0x29

NUMBER_OF_READS = 5
TIME_BETWEEN_READS = 0.1


class testToFNodeManager(ToFNodeManager):
    def setupTest(self):
        self.count = 0
        self.distancesRead = [False, False, False]

    # Override upload data
    def uploadData(self, distanceValues: list[int]) -> None:
        self.count += 1
        for i in range(len(distanceValues)):
            print(f"Sensor {i} with reading: {distanceValues[i]}")
            if distanceValues[i] != None:
                self.distancesRead[i] = True

        if self.count == NUMBER_OF_READS:
            assert self.distancesRead == [True, True, True]
            self._sys_active_handler(False)
            
        sleep(TIME_BETWEEN_READS)


def test_ToFHardware():
    pinsAndAddresses = [(XSHUT_1_PIN, ADDRESS_1),(XSHUT_2_PIN, ADDRESS_2), (XSHUT_3_PIN, ADDRESS_3)]
    ToFNode = testToFNodeManager(pinsAndAddresses, startActive=True)
    ToFNode.setupTest()
    # Start reading sensors
    ToFNode._sys_active_handler(True)
    ToFNode.startObjectDetection()