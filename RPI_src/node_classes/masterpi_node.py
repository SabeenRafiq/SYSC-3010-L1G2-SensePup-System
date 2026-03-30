"""
Filename: masterpi_node.py
Author: Amelia Percival
Date: 2026, March 4th
Version: 1.0
Description: This script contains classes relevant to the Master Pi Node in the SensePup project
"""
import re
import sys
import os
from twilio.rest import Client
import subprocess

# Add parent directory to the system path
git_dir = subprocess.run(["git", "rev-parse", "--git-dir"], capture_output=True, text=True)
sys.path.append(os.path.join(git_dir.stdout.strip(), '../RPI_src'))

from firebase_classes import firebase_connection_tables as fbct
import helpers

class MasterPiNodeManager:
    def __init__(self):
        self.dbConn = None
        self._is_running = False

        self._hapticsPattern = [0, 0] # 0 is left, 1 is right

        self._tof_info = {"readings": [], 
                          "sensorControl": {"pollingActive": False, "samplingRate": 0},
                          "sensorCount": 0}

        self._camInfo = {"confidence": 0, 
                         "obstacleDetected": [], 
                         "cameraControl": {"captureInterval": 0, 
                                           "streamActive": False}}

        self._contactInfo = []

        self._helpInfo = {"isRequested": False, "lat": 0, "long": 0}

        self._streams = {}
    
    def initialize_node(self):
        """Set up the Firebase connection and Haptics Controller."""
        self.dbConn = fbct.FirebaseConnection()

        # Start streaming on system status
        self._streams["system_status"] = self.dbConn.create_stream("StartPause", self.handle_run_event)
        self._streams["contacts"] = self.dbConn.create_stream("EmergencyContacts", self.handle_contact_update_event)
    
    def deinit_node(self):
        """Call for cleanup"""
        # Stop all streams

        for stream_key in self._streams:
            self._streams[stream_key].close()
        
        self._streams = {}
    
    def handle_camera_event(self, msg):
        """Handle camera data event"""
        print("Message type: " + msg["event"])
        if msg["event"] == "put" or msg["event"] == "patch":
            print("Received data from path " + msg["path"])
            print(msg["data"])

            if msg["data"] == None:
                print("Table deleted. No action taken")
                return
            
            if msg["path"] != "/":
                print("No action taken")
                return

            self.updateCamData(msg["data"])
            self.make_decision()
            self.send_haptics()

    def handle_tof_event(self, msg):
        """Handle tof data event"""
        print("Message type: " + msg["event"])
        if msg["event"] == "put" or msg["event"] == "patch":
            print("Received data from path " + msg["path"])
            print(msg["data"])

            if msg["data"] == None:
                print("Table deleted. No action taken")
                return
            
            if msg["path"] == "/":
                readings = msg["data"]["readings"] if "readings" in msg["data"] else None
                pollingActive = msg["data"]["sensorControl"]["pollingActive"] if "sensorControl" in msg["data"] and "pollingActive" in msg["data"]["sensorControl"] else None
                samplingRate = msg["data"]["sensorControl"]["samplingRate"] if "sensorControl" in msg["data"] and "samplingRate" in msg["data"]["sensorControl"] else None
                sensorCount = msg["data"]["sensorCount"] if "sensorCount" in msg["data"] else None
            else:
                print("No action taken")
                return

            self.updateToFData(readings, pollingActive, samplingRate, sensorCount)
            self.make_decision()
            self.send_haptics()

    def handle_contact_update_event(self, msg):
        """Handle contact info update event"""
        print("Message type: " + msg["event"])
        if msg["event"] == "put" or msg["event"] == "patch":
            print("Received data from path " + msg["path"])
            print(msg["data"])

            if msg["data"] == None:
                print("Table deleted. No action taken")
                return
            
            if msg["path"] != "/":
                print("No action taken")
                return

            if msg["event"] == "put":
                self.update_contact_info(msg["data"])
            else: # patch event
                self.add_contact_info(msg["data"])

    def handle_help_event(self, msg):
        """Handle help request event"""
        print("Message type: " + msg["event"])
        if msg["event"] == "put" or msg["event"] == "patch":
            print("Received data from path " + msg["path"])
            if msg["path"] == "/": print(f"Received data at time {msg["data"]["timestamp"]}: ")
            print(msg["data"])

            if msg["data"] == None:
                print("Table deleted. No action taken")
                return
            
            if msg["path"] == "/":
                is_req = msg["data"]["isRequested"] if "isRequested" in msg["data"] else None
                lat = msg["data"]["lat"] if "lat" in msg["data"] else None
                long = msg["data"]["long"] if "long" in msg["data"] else None
            else:
                print("No action taken")
                return

            if is_req != None and is_req:
                self.update_help(msg["data"])
                self.send_sms()

    def handle_run_event(self, msg):
        """Handle system update (start/stop) request"""
        print("Message type: " + msg["event"])
        if msg["event"] == "put" or msg["event"] == "patch":
            print("Received data from path " + msg["path"])
            print("Received data: ")
            print(msg["data"])

            if msg["data"] == None:
                return
            
            if (msg["path"] == '/value' and msg["data"] == "start") or (msg["path"] == '/' and msg["data"]["value"] == "start"):
                self.start()
            else:
                self.stop()

    def start(self):
        """Call to start node functions"""
        self._is_running = True

        self.dbConn.clear_database()

        # Start streaming on HapticsData
        self._streams["tof"] = self.dbConn.create_stream("ToFSubsystem", self.handle_tof_event)
        self._streams["camera"] = self.dbConn.create_stream("CameraSubsystem", self.handle_camera_event)
        self._streams["help"] = self.dbConn.create_stream("HelpRequested", self.handle_help_event)
    
    def stop(self):
        """Call to stop node functions. Should only be called after start()"""
        self._is_running = False

        # Stop streaming on ToF Data
        if "tof" in self._streams:
            self._streams["tof"].close()
            del self._streams["tof"]
        
        # Stop streaming on Camera Data
        if "camera" in self._streams:
            self._streams["camera"].close()
            del self._streams["camera"]
        
        # Stop streaming on Camera Data
        if "help" in self._streams:
            self._streams["help"].close()
            del self._streams["help"]
    
    def updateCamData(self, info):
        """Update the Node Manager's interval view of current camera situation"""
        helpers.updateDictRecursively(self._camInfo, info)
    
    def updateToFData(self, info):
        """Update the Node Manager's internal view of the current ToF sensor situation"""
        helpers.updateDictRecursively(self._tof_info, info)
    
    def update_contact_info(self, contacts: dict):
        """Overwrite contact info used by node to send SMS messages
        
        Parameters: contacts (dict): dictionary of contact info to add. Can be in format {key : {name: str, phoneNumber: str}, } or {name : str, phoneNumber: str}
        """
        if isinstance(contacts[next(iter(contacts))], dict):
            self._contactInfo = [contacts[contact] for contact in contacts]
        else:
            self._contactInfo = [contacts]

    def add_contact_info(self, contacts: dict):
        """Add contacts info.
        
        Parameters: contacts (dict): dictionary of contact info to add. Can be in format {key : {name: str, phoneNumber: str}, } or {name : str, phoneNumber: str}
        """
        if isinstance(contacts[next(iter(contacts))], dict):
            for contact in contacts:
                self._contactInfo.append(contacts[contact])
        else:
            self._contactInfo.append(contacts)

    def update_help(self, info: dict):
        """Update the current lat and long"""
        helpers.updateDictRecursively(self._helpInfo, info)

    def make_decision(self):
        """Calculate appropriate Haptics values based on the current internal view of Camera and ToF situation"""
        # ToF values in centimeters
        INVALID_DIST = 819.0
        MAX_DIST = 200.0
        DIST_THRESHOLD = 70.0
        MIN_DIST = 0.1

        # Camera values in milliseconds
        MAX_TTC = float('inf')
        TTC_THRESHOLD = 0.8 * 1000 # Calibrate based on environment
        MIN_TTC = 0.0

        TOF_WEIGHT = 0.7
        CAM_WEIGHT = 0.3

        MIN_PROB_THRESHOLD = 0.3
        MAX_PROB_THRESHOLD = 0.8

        tof_prob_collision = [0, 0, 0] # 0 is left, 1 is front, 2 is right
        cam_prob_collision = [0, 0, 0] # 0 is left, 1 is front, 2 is right
        final_prob_collision = [0, 0, 0] # 0 is left, 1 is front, 2 is right    
        
        for i in range(min(len(self._tof_info["readings"]), 3)):
            dist = self._tof_info["readings"][i]
            if dist == INVALID_DIST:
                dist = 1.0
            elif dist >= MAX_DIST:
                dist = 1.0
            elif dist <= DIST_THRESHOLD:
                dist = 0.0
            elif dist <= MIN_DIST:
                dist = 0.0
            else:
                # Linearly convert distance to inverse chance of collision.
                dist = dist / DIST_THRESHOLD
            
            tof_prob_collision[i] = max(0, 1 - dist) # set the chance of collision
        print(f"ToF readings: {self._tof_info['readings']}, converted to collision probabilities: {[max(0, 1 - (dist / DIST_THRESHOLD)) for dist in self._tof_info['readings']]}")

        for i in range(min(len(self._camInfo["obstacleDetected"]), 3)):
            ttc = self._camInfo["obstacleDetected"][i]
            if ttc == MAX_TTC:
                ttc = 1.0
            elif ttc <= TTC_THRESHOLD:
                ttc = 0.0
            elif ttc <= MIN_TTC:
                ttc = 0.0
            else:
                # Linearly convert TTC to inverse chance of collision.
                ttc = ttc / TTC_THRESHOLD
            
            cam_prob_collision[i] = max(0, 1 - ttc) # set the chance of collision

        print(f"Camera TTC values: {self._camInfo['obstacleDetected']}, converted to collision probabilities: {[max(0, 1 - (ttc / TTC_THRESHOLD)) for ttc in self._camInfo['obstacleDetected']]}")

        for i in range(3):
            final_prob_collision[i] = TOF_WEIGHT * tof_prob_collision[i] + CAM_WEIGHT * cam_prob_collision[i]
        print(f"Final collision probabilities (weighted average of ToF and Camera): {final_prob_collision}")

        # Determine the least imminent collision and set haptics pattern accordingly
        min_index = final_prob_collision.index(min(final_prob_collision))
        print(f"Final collision probabilities: {final_prob_collision}, min index: {min_index}, min probability: {final_prob_collision[min_index]}")

        if all(x > MAX_PROB_THRESHOLD for x in final_prob_collision):
            print("Significant collision risk detected in all directions. Maximum haptics feedback will be sent.")
            self._hapticsPattern = [1.0, 1.0]
        elif all(x <= MIN_PROB_THRESHOLD for x in final_prob_collision):
            print("No significant collision risk detected. No haptics feedback will be sent.")
            self._hapticsPattern = [0.0, 0.0]
        elif final_prob_collision[min_index] <= MIN_PROB_THRESHOLD:
            if min_index == 0: # left
                self._hapticsPattern = [0.0, final_prob_collision[1]*0.5 + final_prob_collision[2]*0.5]
            elif min_index == 1: # front
                self._hapticsPattern = [0.0, 0.0]
            else: # right
                self._hapticsPattern = [final_prob_collision[0]*0.5 + final_prob_collision[1]*0.5, 0.0]

    def send_haptics(self):
        """Send the calculated haptics values to Haptics Node"""
        if len(self._hapticsPattern) >= 2:
            self.dbConn.write_haptics_data(self._hapticsPattern[0], self._hapticsPattern[1])
    
    def is_valid_email(self, email):
        """Helper function to check if email is valid"""
        regex = r'^\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        return re.fullmatch(regex, email) != None
    
    def is_valid_phone_number(self, phone_number):
        """Helper function to check if phone number is valid.
        
        The valid format is 10 digits preceding by a country code.
        """
        regex = r'^\+\d{1,3}\d{10}$'
        return re.fullmatch(regex, phone_number) != None

    def send_sms(self):
        """Send SMS message to the contacts stored."""
        #account_sid = ' '
        #auth_token = ' '

        client = Client(account_sid, auth_token)

        message_body = 'HELP REQUESTED AT {Latitude, Longitude} : ' + str(self._helpInfo['lat']) + ', ' + str(self._helpInfo['long'])
        
        for contact in self._contactInfo:
            if self.is_valid_email(contact["phoneNumber"]):
                print("Sending email")
                email = contact["phoneNumber"]

                subject = "SensePup Help Request"

                subprocess.run('echo -e {message_body} | s-nail -A gmail -s "{subject}" {email}', shell=True)
            elif self.is_valid_phone_number(contact["phoneNumber"]):
                print("Sending SMS")
                num = contact["phoneNumber"]
                message = client.messages.create(from_='+12362434640', body =message_body, to =num)
                #Phone number must have country code and no - or spaces
            else:
                print(f"Invalid contact info for {contact['name']}. No message sent.")
                return

            print(f"Sending location lat:{self._helpInfo['lat']}, long:{self._helpInfo['long']} to {contact['name']} at {contact['phoneNumber']}")
