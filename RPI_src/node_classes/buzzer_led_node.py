"""
Node Manager and Controllers for the User Feedback Subsystem (Buzzer/LED)
"""

from firebase_connection_tables import FirebaseConnection


class FeedbackNodeManager:

    def __init__(self):
        self.dbConn = None
        self._streams = {}
        self._is_running = False

        self.buzzer = None
        self.led = None

    def initialize_node(self, feedback_handler, help_handler, run_handler):

        self.dbConn = FirebaseConnection()

        self.buzzer = BuzzerController(self.dbConn)
        self.led = LEDController(self.dbConn, self.buzzer)

        self._feedback_handler = feedback_handler
        self._help_handler = help_handler

        self._streams["system_status"] = self.dbConn.create_stream(
            "StartPause",
            run_handler
        )

    def start(self):

        if not self._is_running:

            print("\n>>> FEEDBACK NODE: STARTING (Active Mode) <<<")

            self._streams["feedback"] = self.dbConn.create_stream(
                "BuzzerLedData",
                self._feedback_handler
            )

            self._streams["help"] = self.dbConn.create_stream(
                "HelpRequested",
                self._help_handler
            )

            self._is_running = True

    def stop(self):

        if self._is_running:

            print("\n>>> FEEDBACK NODE: STOPPING (Idle Mode) <<<")

            if "feedback" in self._streams:
                self._streams["feedback"].close()

            if "help" in self._streams:
                self._streams["help"].close()

            self._is_running = False

    def deinit_node(self):

        for key in list(self._streams.keys()):
            try:
                self._streams[key].close()
            except:
                pass

        self._streams = {}


class BuzzerController:

    def __init__(self, dbConn):
        self.state = False
        self.dbConn = dbConn

    def play_emergency(self, is_active, update_db=True):

        if bool(is_active) == self.state:
            return  # avoid redundant prints / updates

        self.state = bool(is_active)

        if self.state:
            print("\n[HARDWARE SIM] BUZZER: >>> SOUNDING (BEEP BEEP) <<<")
        else:
            print("\n[HARDWARE SIM] BUZZER: --- SILENT ---")

        if not update_db:
            return  # IMPORTANT: do not write to Firebase when reacting to Firebase events

        current = self.dbConn.read_data("BuzzerLedData") or {}
        led_val = current.get("ledStatus", 0)

        self.dbConn.write_buzzer_led_data(
            buzzer_on=self.state,
            led_code=led_val
        )


class LEDController:

    def __init__(self, dbConn, buzzer):

        self.dbConn = dbConn
        self.buzzer = buzzer
        self.state = 0


    def set_status(self, code, update_db=True):

        if code == self.state:
            return

        self.state = code

        if code == 1:
            print("\n[HARDWARE SIM] RED LED: >>> SOLID ON <<<")

        elif code == 0:
            print("\n[HARDWARE SIM] RED LED: --- OFF ---")

        if update_db:
            current = self.dbConn.read_data("BuzzerLedData") or {}
            current_buzzer = bool(current.get("buzzerActive", False))

            self.dbConn.write_buzzer_led_data(
                buzzer_on=current_buzzer,
                led_code=self.state
            )
            