"""
Filename: ToF_node.py
Author: Michael Boucouvalas
Date: 2026, March 4th
Version: 1.0
Description: This script contains classes relevant to the ToF Node in the SensePup project
"""
from gpiozero import DigitalOutputDevice
from time import sleep
import adafruit_vl53l1x
import adafruit_vl53l0x
import board
import busio
import sys
import os

# Add parent directory to the system path
sys.path.append(os.path.join(os.getcwd(), '../..'))

from firebase_classes import firebase_connection_tables as fbct

class ToFNodeManager:
    def __init__(self, pinsAndAddresses: list[tuple[int, int]], startActive=False):
        if pinsAndAddresses is None:
            print("Warning: No ToF sensor connected, testing purposes only")
            self.sensors = None
            
        else:
            self.sensors = self.setToFAddresses(pinsAndAddresses)

        self.dbConn = fbct.FirebaseConnection()

        self.dbConn.create_stream("StartPause", self._sys_active_handler)

        self.active = startActive

    def setToFAddresses(self, pinsAndAddresses: list[tuple[int, int]], defaultAddress=0x29) -> list[adafruit_vl53l1x.VL53L1X]:
        """
        In I2C ToFs/Motor Contollers have set address values determined by hardware.
        This means that multiple pieces of the same hardware will have the same address.
        This causes a data race issue. We can use the XSHUT pin to turn on each piece of 
        hardware sequentially, and override the address using software.

        input: 
            pinsAndAddresses: A list of tuples which contains
            the GPIO pin and the desired Address to be set

            Format: [(XSHUTPIN1, Address1),..., (XSHUTPINX, AddressX)]

            defaultAddress: The address set by hardware

        output:
            Sensor objects

        """
        xshuts = [None] * len(pinsAndAddresses)
        ToFSensors = [None] * len(pinsAndAddresses)
        # Set all XSHUT pins to low (Turn off) Hardware
        for i in range(0, len(pinsAndAddresses)):
            pin = pinsAndAddresses[i][0]
            xshuts[i] = DigitalOutputDevice(pin)
            xshuts[i].off()

        i2c = busio.I2C(board.SCL, board.SDA)

        # Acts like a mutex for I2C
        while not i2c.try_lock():
            pass

        currentAddresses = i2c.scan()
        i2c.unlock()
        # Turn on pins one at a time and set address
        for i in range(0, len(pinsAndAddresses)):
            pin = pinsAndAddresses[i][0]
            address = pinsAndAddresses[i][1]
            xshuts[i].on()
            sleep(0.05)

            currentAddress = defaultAddress
            # If address has already changed
            # Be careful this can lead to accessing the wrong hardware
            if address != defaultAddress and address in currentAddresses:
                currentAddress = address
    
            try:
                sensor = adafruit_vl53l0x.VL53L0X(i2c, address=currentAddress)
            except RuntimeError:
                print("Try creating vl53l1x")
                sensor = adafruit_vl53l1x.VL53L1X(i2c, address=currentAddress)
            sensor.set_address(address)
            ToFSensors[i] = sensor
            sleep(0.01)

        return ToFSensors 


    def readToFValues(self) -> list[int]:
        """
        Outputs sensor values as a list
        """

        distanceValues = []
        for sensor in self.sensors:
            distance = sensor.distance
            if type(sensor) == adafruit_vl53l1x.VL53L1X and distance == None:
                # Standardize out of range value with VL53L0X 
                distance = 819.0
            distanceValues.append(distance)
            #sleep(0.01) # May be needed 

        return distanceValues


    def uploadData(self, distanceValues: list[int]) -> None:
        """
        Upload data to the database

        input: 
            list of distance values to upload to database
        """

        self.dbConn.write_tof_data(distanceValues)
        
    def _sys_active_handler(self, sys_status):
        if sys_status:
            self.active = True
            if self.sensors is not None:
                self.startObjectDetection()
        else:
            self.active = False
    
    def get_active(self):
        return self.active

    def startObjectDetection(self) -> None:
        """
        General function for object detection 
        """
        for sensor in self.sensors:
            if type(sensor) == adafruit_vl53l1x.VL53L1X:
                sensor.distance_mode = 1
                sensor.start_ranging()
            elif type(sensor) == adafruit_vl53l0x.VL53L0X:
                sensor.start_continuous()
            else:
                raise RuntimeError("Unkown sensor type")


        while self.active: 
            distanceValues = self.readToFValues()
            self.uploadData(distanceValues)
            sleep(1)
