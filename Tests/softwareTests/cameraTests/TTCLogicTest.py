"""
Filename: TTCLogicTest
Author: Michael Boucouvalas
Date: 2026, March 16th
Version: 1.0
Description: Tests logic for calculating TTC from bounding boxes
"""
import sys
import os
import numpy as np
import pytest
from time import sleep

# Add parent directory to the system path
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../..', 'RPI_src'))

from test_camera_node import TestCameraNodeManager

# Predefine bounding boxes for 3 frames, get the TTC for the left, middle, right after each frame
# box shape: ymin, xmin, ymax, xmax

# All boxes start the same size in each respective third of the frame
# First obj increases width, 2nd reduces, last stays the same
frame1 = [
    np.array([0.8, 0.1, 0.6, 0.3]), 
    np.array([0.8, 0.4, 0.6, 0.6]), 
    np.array([0.8, 0.7, 0.6, 0.9])
          ]

frame2 = [
    np.array([0.8, 0.05, 0.6, 0.3]), 
    np.array([0.8, 0.45, 0.6, 0.6]), 
    np.array([0.8, 0.7, 0.6, 0.9])
          ]

frame3 = [
    np.array([0.8, 0.00, 0.6, 0.4]), 
    np.array([0.8, 0.5, 0.6, 0.6]), 
    np.array([0.8, 0.7, 0.6, 0.9])
          ]

# Use test image for image size
TEST_DIRECTORY = "TTCTest"
SECONDS_BETWEEN_FRAMES = 1
NO_COLLISION = float("inf")

def getWidth(box: np.array) -> int:
    ymin, xmin, ymax, xmax = box.flatten()
    return xmax - xmin

def computeTTC(prevBox, currentBox) -> int:
    prevWidth = getWidth(prevBox)
    currentWidth = getWidth(currentBox)
    dt = SECONDS_BETWEEN_FRAMES * 1000 # convert to ms
    expectedTTC = prevWidth/(currentWidth - prevWidth) * dt
    return expectedTTC

def test_ttcLogic():

    # Setup
    cameraNode = TestCameraNodeManager()
    cameraNode.initPresetFrames(TEST_DIRECTORY, "jpeg")
    cameraNode.captureFrame()

    # First Frame
    cameraNode.setObjectInfo(frame1)
    ttc1 = cameraNode.calcTTC()
    assert ttc1 == [NO_COLLISION, NO_COLLISION, NO_COLLISION]
    sleep(SECONDS_BETWEEN_FRAMES)

    # Second Frame
    cameraNode.updateObjectInfo(frame2)
    ttc2 = cameraNode.calcTTC()
    expectedTTC2 = computeTTC(frame1[0], frame2[0])
    assert ttc2 == pytest.approx([expectedTTC2, NO_COLLISION, NO_COLLISION], abs=50)
    sleep(SECONDS_BETWEEN_FRAMES)

    # Third Frame
    cameraNode.updateObjectInfo(frame3)
    ttc3 = cameraNode.calcTTC()
    expectedTTC3 = computeTTC(frame2[0], frame3[0])
    assert ttc3 == pytest.approx([expectedTTC3, expectedTTC3, NO_COLLISION], abs=50)
    sleep(SECONDS_BETWEEN_FRAMES)
