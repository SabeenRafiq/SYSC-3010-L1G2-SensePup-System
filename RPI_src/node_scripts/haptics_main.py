"""
Filename: haptics_main.py
Author: Amelia Percival
Date: 2026, March 3rd
Version: 1.0
Description: This script contains the main script run to perform Haptics activities in the SensePup Project
"""
import sys
import os

# Add parent directory to the system path
sys.path.append(os.path.join(os.getcwd(), '..'))

from node_classes.haptics_node import HapticsNodeManager

from time import sleep

nodeManager = HapticsNodeManager()

def handle_haptic_event(msg):
    """Handle haptic request by playing the requested haptic."""
    if msg["event"] == "put":
        print("Received data from path " + msg["path"])
        print(f"Received data at time {msg["data"]["timestamp"]}: ")
        print(msg["data"])

        if msg["data"] == None:
            print("Table deleted. No action taken")
            return
        
        strength = []
        if msg["path"] == "/":
            strength = [int(msg["data"]["hapticPatternRight"]), int(msg["data"]["hapticPatternLeft"])]
        else:
            print("No action taken")
            return

        nodeManager.haptics.play("right", strength[1])
        nodeManager.haptics.play("left", strength[0])

def handle_run_event(msg):
    """Handle system update (start/stop) request"""
    if msg["event"] == "put":
        print("Received data from path " + msg["path"])
        print("Received data: ")
        print(msg["data"])

        if msg["data"] == None:
            return
        
        if (msg["path"] == '/value' and msg["data"] == "start") or (msg["path"] == '/' and msg["data"]["value"] == "start"):
            nodeManager.start()
        else:
            nodeManager.stop()

if __name__ == "__main__":
    try:
        nodeManager.initialize_node(handle_haptic_event, handle_run_event)
        while True:
            print("Haptics Node is running")
            sleep(5)
    except KeyboardInterrupt:
        print("Haptics Node shutting down...")
        nodeManager.deinit_node()
        
        



    