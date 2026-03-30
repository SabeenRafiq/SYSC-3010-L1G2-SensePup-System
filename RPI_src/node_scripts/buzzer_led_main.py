"""
Main entry point for the User Feedback Node (Buzzer/LED)
"""

from buzzer_led_node import FeedbackNodeManager
from time import sleep
import sys

nodeManager = FeedbackNodeManager()


# Track last known hardware states
last_led = 0
last_buzzer = False


def handle_feedback_event(msg):

    global last_led, last_buzzer

    if msg["event"] not in ["put", "patch"]:
        return

    data = msg["data"]

    if not data:
        return

    # Firebase sends full snapshot on first connect
    if msg["path"] == "/":

        if "ledStatus" in data:
            last_led = data["ledStatus"]

        if "buzzerActive" in data:
            last_buzzer = data["buzzerActive"]

    # Firebase sends patches like /ledStatus
    else:

        key = msg["path"].strip("/")

        if key == "ledStatus":
            last_led = data

        elif key == "buzzerActive":
            last_buzzer = data

    print(
        f"\n[DATABASE UPDATE] BuzzerLedData received: "
        f"LED={last_led}, BUZZER={last_buzzer}"
    )

    nodeManager.led.set_status(last_led, update_db=False)
    nodeManager.buzzer.play_emergency(last_buzzer, update_db=False)


def handle_help_event(msg):

    if msg["event"] not in ["put", "patch"]:
        return

    data = msg["data"]

    if data is None:
        return

    # full snapshot
    if msg["path"] == "/":

        val = data.get("isRequested")

    # patch update like /isRequested
    else:

        key = msg["path"].strip("/")

        if key != "isRequested":
            return

        val = data

    print(f"\n[DATABASE UPDATE] HelpRequested received: {val}")

    nodeManager.buzzer.play_emergency(val)


def handle_run_event(msg):
    if msg["event"] not in ["put", "patch"]:
        return

    val = msg["data"] if msg["path"] == "/value" else msg["data"].get("value")
    print(f"\n[DATABASE UPDATE] StartPause changed -> {val}")

    # Read current buzzer state from database so we don't accidentally change it
    current = nodeManager.dbConn.read_data("BuzzerLedData") or {}
    current_buzzer = bool(current.get("buzzerActive", False))

    if val == "start":
        nodeManager.start()

        # LED ON
        nodeManager.led.set_status(1)  # update_db=True by default

        # Write back: keep buzzerActive the same, only change LED
        nodeManager.dbConn.write_buzzer_led_data(
            buzzer_on=current_buzzer,
            led_code=1
        )

    elif val == "pause":
        nodeManager.stop()

        # LED OFF
        nodeManager.led.set_status(0)

        # Write back: keep buzzerActive the same, only change LED
        nodeManager.dbConn.write_buzzer_led_data(
            buzzer_on=current_buzzer,
            led_code=0
        )


if __name__ == "__main__":

    try:

        nodeManager.initialize_node(
            handle_feedback_event,
            handle_help_event,
            handle_run_event
        )
        
        print("\n[SYSTEM INIT] Initializing BuzzerLedData to defaults...")
        nodeManager.dbConn.write_buzzer_led_data(buzzer_on=False, led_code=0)
        print("[SYSTEM INIT] BuzzerLedData = buzzerActive(False), ledStatus(0)")

        print(">>> Feedback Node initialized. Press Ctrl+C to exit.")

        while True:
            sleep(5)

    except KeyboardInterrupt:

        print("\n[SYSTEM] Shutting down Feedback Node")

        nodeManager.deinit_node()

        sys.exit(0)