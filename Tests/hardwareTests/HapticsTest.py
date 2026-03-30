# SPDX-FileCopyrightText: 2017 Tony DiCola for Adafruit Industries
# SPDX-License-Identifier: MIT
"""
Filename: HapticsTest.py
Author: Amelia Percival
Date: 2026, March 119th
Version: 1.0
Description: This test script tests the ability to play haptics on the actuators. Use the prompt to select which to play on.
"""

# Simple demo of the DRV2605 haptic feedback motor driver.
# Will play all 123 effects in order for about a half second each.
import time

import board
import busio
from adafruit_extended_bus import ExtendedI2C as I2C

import adafruit_drv2605

# Initialize I2C bus and DRV2605 module.
device0_i2c = I2C(3)
device1_i2c = I2C(5)
device0_drv = adafruit_drv2605.DRV2605(device0_i2c)
device1_drv = adafruit_drv2605.DRV2605(device1_i2c)
# Main loop runs forever trying each effect (1-123).
# See table 11.2 in the datasheet for a list of all the effect names and IDs.
#   http://www.ti.com/lit/ds/symlink/drv2605.pdf
effects = [[76], [78], [80, 80], [78, 78], [80, 80, 80]]
effect_index = 0

drivers = []

print("Which device would you like to test? (0 or 1 or 2 for both)")
device_num = int(input())
if device_num == 0:
    drivers.append(device0_drv)
elif device_num == 1:
    drivers.append(device1_drv)
elif device_num == 2:
    drivers.append(device0_drv)
    drivers.append(device1_drv)
else:
    print("Invalid input, defaulting to device 0")
    drivers.append(device0_drv)

while True:
    print(f"Playing effect #{effects[effect_index]}")
    for driver in drivers:
        for i in range(8):
            if i < len(effects[effect_index]):
                slot_effect = effects[effect_index][i]
                driver.sequence[i] = adafruit_drv2605.Effect(slot_effect)  # Set the effect on the given slot.
            else:
                driver.sequence[i] = adafruit_drv2605.Effect(0)  # Set the effect on the given slot.
    # You can assign effects to up to 8 different slots to combine
    # them in interesting ways. Index the sequence property with a
    # slot number 0 to 7.
    # Optionally, you can assign a pause to a slot. E.g.
    # drv.sequence[1] = adafruit_drv2605.Pause(0.5)  # Pause for half a second
    # for slot in range(8):
    #     print(f"Slot {slot}: {driver.sequence[slot]}")
    #     driver.sequence[slot] = adafruit_drv2605.Effect(effects[effect_index])  # Set the effect on slot 0.
    for i in range(5):
        for driver in drivers:
            driver.play()  # play the effect
        time.sleep(1)  # for 0.5 seconds

    for driver in drivers:
        driver.stop()  # and then stop (if it's still running)
    # Increment the effect index and wrap around.
    effect_index += 1
    if effect_index > len(effects) - 1:
        effect_index = 0