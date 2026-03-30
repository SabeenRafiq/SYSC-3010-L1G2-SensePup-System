"""
Filename: test_masterpi_sw.py
Author: Amelia Percival
Date: 2026, March 19th
Version: 1.0
Description: This script contains software unit tests for master pi node classes
"""
import subprocess
import sys
import os

# Add parent directory to the system path
git_dir = subprocess.run(["git", "rev-parse", "--git-dir"], capture_output=True, text=True)
sys.path.append(os.path.join(git_dir.stdout.strip(), '../RPI_src'))

from node_classes.masterpi_node import MasterPiNodeManager

def test_updateCamData():
    node = MasterPiNodeManager()
    cam_info = {
        "cameraControl": {
            "streamActive": 1,
            "captureInterval": 50
        },
        "obstacleDetected": True,
        "confidence": 0.85
    }
    node.updateCamData(cam_info)
    assert node._camInfo == cam_info

    cam_info_update = {
        "cameraControl": {
            "streamActive": 0
        },
        "obstacleDetected": False,
        "confidence": 0.9
    }
    node.updateCamData(cam_info_update)
    cam_info_update["cameraControl"]["captureInterval"] = 50 # unchanged value should persist
    assert node._camInfo == cam_info_update

def test_updateToFData():
    node = MasterPiNodeManager()
    tof_info = {
        "sensorControl": {
            "pollingActive": True,
            "samplingRate": 100
        },
        "readings": [1.5, 2.0, 3.0],
        "sensorCount": 3
    }
    node.updateToFData(tof_info)
    assert node._tof_info == tof_info

    tof_info_update = {
        "sensorControl": {
            "pollingActive": False
        },
        "readings": [1.0, 1.5],
        "sensorCount": 2
    }
    node.updateToFData(tof_info_update)
    tof_info_update["sensorControl"]["samplingRate"] = 100 # unchanged value should persist
    assert node._tof_info == tof_info_update

    tof_info_partial_update = {
        "readings": [0.5, 1.0, 1.5]
    }
    node.updateToFData(tof_info_partial_update)
    tof_info_update["readings"] = tof_info_partial_update["readings"] # only readings should update
    assert node._tof_info == tof_info_update

def test_update_contact_info():
    node = MasterPiNodeManager()
    contacts = {
        "randomKey": {
            "name": "Alice",
            "phoneNumber": "1234567890"
        },
        "anotherKey": {
            "name": "Bob",
            "phoneNumber": "0987654321"
        }
    }

    expected_contacts = [
        {"name": "Alice", "phoneNumber": "1234567890"},
        {"name": "Bob", "phoneNumber": "0987654321"}
    ]
    node.update_contact_info(contacts)
    assert node._contactInfo == expected_contacts

    # Test overwrite with new contacts
    new_contacts = {
        "randomKey": {
            "name": "Charlie",
            "phoneNumber": "5555555555"
        }
    }
    node.update_contact_info(new_contacts)
    assert node._contactInfo == [new_contacts["randomKey"]]

    # Test overwrite with flat dictionary format
    flat_contacts = {
        "name": "David",
        "phoneNumber": "4444444444"
    }
    node.update_contact_info(flat_contacts)
    assert node._contactInfo == [flat_contacts]

def test_add_contact_info():
    node = MasterPiNodeManager()
    initial_contacts = {
        "randomKey": {
            "name": "Alice",
            "phoneNumber": "1234567890"
        }
    }
    node.add_contact_info(initial_contacts)
    assert node._contactInfo == [{"name": "Alice", "phoneNumber": "1234567890"}]

    new_contacts = {
        "anotherKey": {
            "name": "Bob",
            "phoneNumber": "0987654321"
        }
    }
    expected_contacts = [
        {"name": "Alice", "phoneNumber": "1234567890"},
        {"name": "Bob", "phoneNumber": "0987654321"}
    ]
    node.add_contact_info(new_contacts)
    assert node._contactInfo == expected_contacts

    # Test adding flat dictionary format
    flat_contact = {
        "name": "Charlie",
        "phoneNumber": "5555555555"
    }
    expected_contacts.append(flat_contact)
    node.add_contact_info(flat_contact)
    assert node._contactInfo == expected_contacts

def test_update_help():
    node = MasterPiNodeManager()
    help_info = {
        "isRequested": True,
        "lat": 37.7749,
        "long": -122.4194
    }
    node.update_help(help_info)
    assert node._helpInfo == help_info

    help_info_update = {
        "lat": 40.7128
    }
    node.update_help(help_info_update)
    help_info["lat"] = help_info_update["lat"] # only lat should update
    assert node._helpInfo == help_info

def test_is_valid_email():
    node = MasterPiNodeManager()
    assert node.is_valid_email("test@example.com") == True
    assert node.is_valid_email("invalid-email") == False
    assert node.is_valid_email("test@.com") == False
    assert node.is_valid_email("test@domain") == False
    assert node.is_valid_email("6548897888") == False

def test_is_valid_phone_number():
    node = MasterPiNodeManager()
    assert node.is_valid_phone_number("+11234567890") == True
    assert node.is_valid_phone_number("123-456-7890") == False
    assert node.is_valid_phone_number("(123) 456-7890") == False
    assert node.is_valid_phone_number("123456789") == False
    assert node.is_valid_phone_number("1234567890") == False
    assert node.is_valid_phone_number("test@mail.com") == False

def test_make_decision_collision_all():
    node = MasterPiNodeManager()
    
    node._camInfo = {
        "cameraControl": {
            "streamActive": 1,
            "captureInterval": 50
        },
        "obstacleDetected": [0, 0, 0],
        "confidence": 0.85
    }
    node._tof_info = {
        "sensorControl": {
            "pollingActive": True,
            "samplingRate": 100
        },
        "readings": [1.5, 2.0, 3.0],
        "sensorCount": 3
    }
    node.make_decision()
    assert node._hapticsPattern == [1.0, 1.0]

def test_make_decision_collision_none():
    node = MasterPiNodeManager()
    
    node._camInfo = {
        "cameraControl": {
            "streamActive": 1,
            "captureInterval": 50
        },
        "obstacleDetected": [200*1000, 200*1000, 200*1000],
        "confidence": 0.85
    }
    node._tof_info = {
        "sensorControl": {
            "pollingActive": True,
            "samplingRate": 100
        },
        "readings": [200, 200, 200],
        "sensorCount": 3
    }
    node.make_decision()
    assert node._hapticsPattern == [0.0, 0.0]

def test_make_decision_collision_right():
    node = MasterPiNodeManager()
    
    node._camInfo = {
        "cameraControl": {
            "streamActive": 1,
            "captureInterval": 50
        },
        "obstacleDetected": [200*1000, 200*1000, 200],
        "confidence": 0.85
    }
    node._tof_info = {
        "sensorControl": {
            "pollingActive": True,
            "samplingRate": 100
        },
        "readings": [200, 30, 50],
        "sensorCount": 3
    }
    node.make_decision()
    assert node._hapticsPattern[1] > 0.5 and node._hapticsPattern[0] < 0.5

def test_make_decision_collision_left():
    node = MasterPiNodeManager()
    
    node._camInfo = {
        "cameraControl": {
            "streamActive": 1,
            "captureInterval": 50
        },
        "obstacleDetected": [200, 200*1000, 200*1000],
        "confidence": 0.85
    }
    node._tof_info = {
        "sensorControl": {
            "pollingActive": True,
            "samplingRate": 100
        },
        "readings": [30, 50, 200],
        "sensorCount": 3
    }
    node.make_decision()
    assert node._hapticsPattern[1] < 0.5 and node._hapticsPattern[0] > 0.5