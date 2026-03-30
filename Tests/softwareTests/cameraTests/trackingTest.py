"""
Author: Michael Boucouvalas
Date: 2026, March 16th
Version: 1.0
Description: Tests the ability to get TTC from a set of images
"""
from test_camera_node import TestCameraNodeManager
import pytest

TEST_DIRECTORY = "TTCTest"

def test_tracking(): 
    cameraNode = TestCameraNodeManager()
    cameraNode.initPresetFrames(TEST_DIRECTORY, "jpeg", displayFrames=False)

    cameraNode.obstacleDetection()