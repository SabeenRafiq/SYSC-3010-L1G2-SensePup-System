import sys, os, time
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from firebase_connection_tables import FirebaseConnection

db = FirebaseConnection()
print("\n--- TEST 8: SIMULATING GUI START/PAUSE ---")
db.write_data({"value": "start", "timestamp": time.time()}, "StartPause")
db.write_buzzer_led_data(buzzer_on=False, led_code=1)
time.sleep(5) # Wait to see "LED: SOLID ON" in main terminal
db.write_data({"value": "pause"}, "StartPause")
db.write_buzzer_led_data(buzzer_on=False, led_code=0)
print("--- TEST 8 Passed ---")


