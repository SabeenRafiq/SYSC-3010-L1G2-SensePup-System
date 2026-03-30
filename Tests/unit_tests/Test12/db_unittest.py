import os
import sys

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
FIREBASE_DIR = os.path.abspath(
    os.path.join(CURRENT_DIR, "..", "..", "..", "RPI_src", "firebase_classes")
)

sys.path.append(FIREBASE_DIR)

from firebase_connection_tables import FirebaseConnection

print("Current dir:", CURRENT_DIR)
print("Firebase dir:", FIREBASE_DIR)
print("Exists:", os.path.exists(os.path.join(FIREBASE_DIR, "firebase_connection_tables.py")))

class DummyFirebaseConnection(FirebaseConnection):
    def __init__(self):
        self.saved_table = None
        self.saved_data = None

    def write_data(self, data, table, keys=None):
        self.saved_table = table
        self.saved_data = data


def test_write_buzzer_led_data():
    print("\n[TEST] Starting software unit test for write_buzzer_led_data()")

    conn = DummyFirebaseConnection()

    print("[ACTION] Calling write_buzzer_led_data(True, 1)")
    conn.write_buzzer_led_data(True, 1)

    print("[VERIFY] Checking table name...")
    assert conn.saved_table == "BuzzerLedData"
    print(f"[PASS] Data was written to table: {conn.saved_table}")

    print("[VERIFY] Checking buzzerActive value...")
    assert conn.saved_data["buzzerActive"] is True
    print(f"[PASS] buzzerActive = {conn.saved_data['buzzerActive']}")

    print("[VERIFY] Checking ledStatus value...")
    assert conn.saved_data["ledStatus"] == 1
    print(f"[PASS] ledStatus = {conn.saved_data['ledStatus']}")

    print("[VERIFY] Checking timestamp exists...")
    assert "timestamp" in conn.saved_data
    print(f"[PASS] timestamp = {conn.saved_data['timestamp']}")

    print("[RESULT] write_buzzer_led_data() unit test PASSED")