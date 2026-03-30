from picamera2 import Picamera2 
import time 
import pytest


def test_camera():
    picam2 = Picamera2() 
    picam2.start() 
    time.sleep(1) 
    array = picam2.capture_array("main")
    assert array is not None and array.size != 0