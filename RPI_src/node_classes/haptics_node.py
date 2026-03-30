"""
Filename: haptics_node.py
Author: Amelia Percival
Date: 2026, March 3rd
Version: 1.0
Description: This script contains classes relevant to the Haptics Node in the SensePup project
"""
import subprocess
import sys
import os

# Add parent directory to the system path
git_dir = subprocess.run(["git", "rev-parse", "--git-dir"], capture_output=True, text=True)
sys.path.append(os.path.join(git_dir.stdout.strip(), '../RPI_src'))

from firebase_classes import firebase_connection_tables as fbct
from node_classes import haptics_stub as hStub

class HapticsNodeManager:
    def __init__(self):
        self.dbConn = None
        self.requested_haptics = [0.0, 0.0] # [left, right] strength values from 0 to 1
        self.haptics = None
        self._is_running = False

        self._haptics_handler = None
        self._run_handler = None

        self._streams = {}
    
    def initialize_node(self, haptics_handler, run_handler):
        """Set up the Firebase connection and Haptics Controller."""
        self.dbConn = fbct.FirebaseConnection()

        self.haptics = HapticsController()
        self.haptics.initialize()

        self._haptics_handler = haptics_handler
        self._run_handler = run_handler

        # Start streaming on system status
        self._streams["system_status"] = self.dbConn.create_stream("StartPause", self._run_handler)
    
    def deinit_node(self):
        """Call for cleanup"""
        # Stop all streams

        for stream_key in self._streams:
            self._streams[stream_key].close()
        
        self._streams = {}

    def start(self):
        """Call to start node functions"""
        self._is_running = True

        # Start streaming on HapticsData
        self._streams["haptics"] = self.dbConn.create_stream("HapticsData", self._haptics_handler)
    
    def stop(self):
        """Call to stop node functions. Should only be called after start()"""
        self._is_running = False

        # Stop streaming on HapticsData
        if "haptics" in self._streams:
            self._streams["haptics"].close()
            del self._streams["haptics"]
    
    def update_req_haptics(self, haptics_info):
        """Update the requested haptics pattern based on the given info
        
        Parameters: haptics_info (dict): dictionary containing the haptics pattern info, expected to have keys "hapticPatternLeft" and "hapticPatternRight"
        """
        self.requested_haptics = [haptics_info["hapticPatternLeft"], haptics_info["hapticPatternRight"]]

class HapticsController:
    """
    Provides control over the haptics in the system.
    The first half of list variables refer to values for haptics on the left, and the other half the right (from the perspective of the user)
    """
    DEVICE_BUS0 = 3
    DEVICE_BUS1 = 5

    EFFECTS = [[76], [78], [80, 80], [78, 78], [80, 80, 80]]
    
    def __init__(self):
        self.strength = [0, 0] # Current strength values for left and right haptics, from 0 to 1
        self.i2c = [None, None]
        self.drv = [None, None]
    
    def initialize(self):
        """
        Set up references to the controller and i2c pins.
        """
        # Setup i2c pins

        # Setup drivers
        self.drv = [hStub.HapticsStub(1, "right"), hStub.HapticsStub(1, "left")]
    
    def play(self, side, strength):
        """
        Play haptic feedback on the given side at a given strength
        
        Parameters:
        side: "left" or "right", the side to play haptics
        strength: a float from 0 (stop) to 1 (full strength)
        """

        if side == "left":
            driver_side = 0
        else:
            driver_side = 1
        
        # Convert the strength to an effect id
        if strength != 0:
            convert_strength = int(strength * (len(self.EFFECTS) - 1)) # Scale strength to number of effects
            effect = self.EFFECTS[convert_strength]

            for i in range(8):
                if i >= len(effect):
                    effect.append(0) # Pad with 0s to ensure effect is the correct length
        else:
            self.stop(side)
            return
        
        prev_effect = self.drv[driver_side].sequence # Prevent mismatch on failure
        self.drv[driver_side].sequence = effect
        
        try:
            self.drv[driver_side].play()
        except:
            self.drv[driver_side].sequence = prev_effect
            
            print("Error while playing haptic on " + side + " side")
            print("Attempted to play the following effect sequence: ")
            print(effect)
        else:
            self.strength[driver_side] = strength
    
    def stop(self, side):
        """
        Stop haptic feedback on the given side
        
        Parameters:
        side: "left" or "right", the side to stop haptics on
        """
        if side == "left":
            self.drv[0].stop()
        else:
            self.drv[1].stop()
    
    def getStatus(self):
        """Return the current play strength of both sides"""
        return self.strength