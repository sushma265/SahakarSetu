from fastapi import APIRouter, Body
from typing import Callable, Any

simulator_router = APIRouter(prefix="/api/hub/hardware/simulate")

_card_scanned_callback = None

def set_card_scanned_callback(cb: Callable[[str, bool], Any]):
    global _card_scanned_callback
    _card_scanned_callback = cb

@simulator_router.post("/scan")
def simulate_hardware_scan(
    card_uid: str = Body(..., embed=True),
    is_out_of_window: bool = Body(False, embed=True)
):
    if _card_scanned_callback:
        res = _card_scanned_callback(card_uid, is_out_of_window)
        return {"status": "success", "simulated": True, "card_uid": card_uid, "result": res}
    return {"status": "error", "message": "No hardware callback attached"}
