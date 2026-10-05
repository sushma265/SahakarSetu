from typing import Protocol

class HardwareInterface(Protocol):
    def on_card_scanned(self, card_uid: str, is_out_of_window: bool = False):
        pass
