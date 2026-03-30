import pyrebase
import os
import json
#from datetime import datetime
import time

class FirebaseConnection:
    """
    Centralized class to handle all communication between the Raspberry Pis 
    and the Firebase Real-time Database for the SensePup project.
    """
    def __init__(self):
        config = json.loads(os.environ['W26SYSC3010PROJECTFIREBASECONFIG'])
        
        #Initialize the Firebase app and the database reference
        self.firebase = pyrebase.initialize_app(config)
        self.db = self.firebase.database()
        print("SensePup Database Connection Initialized.")
        
    def write_data(self, data, table, keys=None):
        """
        Function to push data. 
        - If 'keys' is provided, it updates a specific sub-path.
        - Otherwise, it updates the main 'table' path.
        """
        try:
            if keys:
                self.db.child(table).child(keys).update(data)
            else:
                self.db.child(table).update(data)
        except Exception as e:
            print(f"Write Error on {table}: {e}")
            
    def read_data(self, table, keys=None):
        """
        Function to fetch data.
        Returns the value found at the specified path or None if an error occurs.
        """
        try:
            if keys:
                return self.db.child(table).child(keys).get().val()
            return self.db.child(table).get().val()
        except Exception as e:
            print(f"Read Error on {table}: {e}")
            return None
            
    def create_stream(self, path, callback):
        """
        Creates an asynchronous listener on a specific database path.
        When data at that path changes, the 'callback' function is triggered.
        This is what the Feedback Node uses to react to the Master Pi.
        """
        try:
            print(f"Starting stream listener on: {path}")
            return self.db.child(path).stream(callback)
        except Exception as e:
            print(f"Error creating stream on {path}: {e}")
            
    def clear_database(self):
        """Clears all project tables for a clean start."""
        print("Clearing all project database tables...")
        tables = ["HapticsData", "BuzzerLedData", "CameraSubsystem", "ToFSubsystem"]
        
        payload = {
            "hapticPatternLeft": 0,
            "hapticPatternRight": 0,
            "timestamp": 0
            }
        self.write_data(payload, "HapticsData")

        payload = {
            "buzzerActive": False,
            "ledStatus": 0,
            "timestamp": 0
        }
        self.write_data(payload, "BuzzerLedData")

        payload = {
            "cameraControl":{
                "streamActive": 0,
                "captureInterval": 0 # for 20Hz processing speed
            },
            "obstacleDetected": False,
            "confidence": 0  
        }
        self.write_data(payload, "CameraSubsystem")

        payload = {
            "sensorControl": {
                "pollingActive": False,
                "samplingRate": 0
            },
            "readings": [],
            "sensorCount": 0
        }
        self.write_data(payload, "ToFSubsystem")

    def clear_table(self, table):
        self.db.child(table).remove()
        
    # --- Specialized node functions ---
    
    def write_start_stop(self, start: bool):
        """Pushes start/stop status to the database."""
        payload = {
            "value": "start" if start else "stop",
            "timestamp": time.time()
        }
        self.write_data(payload, "StartPause")
    
    def write_ip_address(self, ipaddr):
        """Pushes the IP address"""
        payload = {
            "address": ipaddr,
            "timestamp": time.time()
            }
        self.write_data(payload, "IPAddress")

    def write_help_request(self, latitude, longitude):
        """Pushes helpRequested status and GPS coordinates."""
        payload = {
            "isRequested": True,
            "lat": latitude,
            "long": longitude,
            "timestamp": time.time()
        }
        self.write_data(payload, "HelpRequested")

    def write_camera_data(self, detected, confidence=0.0):
        """Pushes obstacle types and detection confidence."""
        payload = {
            "cameraControl":{
                "streamActive": True,
                "captureInterval": 50 # for 20Hz processing speed
            },
            "obstacleDetected": detected,
            "confidence": confidence  
        }
        self.write_data(payload, "CameraSubsystem")
        
    def write_tof_data(self, readings):
        """Pushes the array of raw distance readings in mm."""
        payload = {
            "sensorControl": {
                "pollingActive": True,
                "samplingRate": 20
            },
            "readings": readings,
            "sensorCount": len(readings)
        }
        self.write_data(payload, "ToFSubsystem")
        
    def write_haptics_data(self, haptics_id_left, haptics_id_right):
        payload = {
            "hapticPatternLeft": haptics_id_left,
            "hapticPatternRight": haptics_id_right,
            "timestamp": time.time() #.strftime("%Y-%m-%d %H:%M:%S"), # Easy to read
            }
        self.write_data(payload, "HapticsData")
        
    def write_buzzer_led_data(self, buzzer_on, led_code):
        """
        Sends buzzer and LED data
        """
        payload = {
            "buzzerActive": buzzer_on,
            "ledStatus": led_code,
            #"readableTime": datetime.now()#.strftime("%Y-%m-%d %H:%M:%S"), # Easy to read
            "timestamp": time.time()
        }

        self.write_data(payload, "BuzzerLedData")
