import threading
import sys
from .hardware_interface import HardwareInterface

class RFIDReader:
    def __init__(self, callback: HardwareInterface):
        self.callback = callback
        self.running = False
        self.thread = None

    def start(self):
        self.running = True
        self.thread = threading.Thread(target=self._listen_keyboard, daemon=True)
        self.thread.start()

    def stop(self):
        self.running = False
        if self.thread:
            self.thread.join(timeout=1)

    def _listen_keyboard(self):
        """Simulate reading RFID tags which act like keyboard inputs."""
        while self.running:
            try:
                line = sys.stdin.readline()
                if line:
                    uid = line.strip()
                    if uid:
                        # Real RFID readers usually output the UID and a newline
                        self.callback.on_card_scanned(uid)
            except Exception:
                pass
