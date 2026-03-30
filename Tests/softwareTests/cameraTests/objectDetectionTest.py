"""
Author: Michael Boucouvalas
Date: 2026, March 4th
Version: 1.0
Description: This test script tests for communication to the master pi
"""
import os
from test_camera_node import TestCameraNodeManager
import pytest

TEST_DIRECTORY = "TTCTest"

def test_detectObjects():
    cameraNode = TestCameraNodeManager()
    cameraNode.initPresetFrames(TEST_DIRECTORY, "jpeg", displayFrames=False) 
    cameraNode.captureFrame()
    resizedArray = cameraNode.processFrame()
    boxes = cameraNode.objectDetection(resizedArray)
    assert len(boxes) > 3

    cameraNode.displayBoundingBoxes(boxes)