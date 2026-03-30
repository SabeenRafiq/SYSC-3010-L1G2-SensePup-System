"""
Filename: test_haptics_sw.py
Author: Amelia Percival
Date: 2026, March 19th
Version: 1.0
Description: This script contains software unit tests for haptics node classes
"""

import subprocess
import sys
import os

# Add parent directory to the system path
git_dir = subprocess.run(["git", "rev-parse", "--git-dir"], capture_output=True, text=True)
sys.path.append(os.path.join(git_dir.stdout.strip(), '../RPI_src'))

from node_classes.haptics_node import HapticsNodeManager

def test_update_req_haptics():
    node = HapticsNodeManager()
    haptics_info = {
        "hapticPatternLeft": 0.5,
        "hapticPatternRight": 0.8
    }
    node.update_req_haptics(haptics_info)
    assert node.requested_haptics == [0.5, 0.8]

    haptics_info_update = {
        "hapticPatternLeft": 0.2,
        "hapticPatternRight": 0.9
    }
    node.update_req_haptics(haptics_info_update)
    assert node.requested_haptics == [0.2, 0.9]