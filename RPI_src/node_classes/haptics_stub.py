"""
Filename: haptics_stub.py
Author: Amelia Percival
Date: 2026, March 3rd
Version: 1.0
Description: This file is meant to replace the haptics actuators and controllers
    for testing purposes in the SensePup project
"""

class HapticsStub:
    def __init__(self, id, side):
        self.id = id
        self.side = side
        self.strength = 0
        self.sequence = [0] * 8
    
    def play(self):
        print(f"Playing haptic {self.id} on {self.side} side with the following sequence effect:")
        print(self.sequence)
    
    def stop(self):
        print(print(f"STOPPED playing haptic {self.id} on {self.side} side"))