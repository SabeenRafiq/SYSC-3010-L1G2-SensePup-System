import sys, os, time
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from firebase_connection_tables import FirebaseConnection

db = FirebaseConnection()
print("\n--- TEST 3: SIMULATING GUI help ---")
#db.write_help_request({"isRequested": True, "lat": 1111, "long": 2222, "timestamp": time.time()}, "HelpRequested")
db.write_data({"isRequested": True, "timestamp": time.time()}, "HelpRequested")
db.write_buzzer_led_data(buzzer_on=True, led_code=1)
time.sleep(5) # Wait 
#db.write_help_request({"isRequested": False, "lat": 1111, "long": 2222, "timestamp": time.time()}, "HelpRequested")
db.write_data({"isRequested": False, "timestamp": time.time()}, "HelpRequested")
db.write_buzzer_led_data(buzzer_on=False, led_code=1)
print("--- TEST 3 Passed ---")



