import os, time, uuid
from .hlc import parse_hlc

EVENT_TYPES = ("LEARNER_REGISTERED", "LESSON_COMPLETED", "QUIZ_ATTEMPT", "ATTENDANCE_MARKED", "PROFILE_UPDATED", "CERT_REQUESTED")
FIELDS = ("id", "device_id", "learner_id", "programme_id", "type", "payload", "hlc", "sig")

def uuid7(ms: int | None = None) -> str:
    ms = int(time.time() * 1000) if ms is None else ms
    b = bytearray(ms.to_bytes(6, "big") + os.urandom(10))
    b[6] = (b[6] & 0x0F) | 0x70
    b[8] = (b[8] & 0x3F) | 0x80
    return str(uuid.UUID(bytes=bytes(b)))

def make_event(device_id, learner_id, programme_id, type_, payload, hlc, id_=None) -> dict:
    """Unsigned event (sign with sign_event)."""
    return {"id": id_ or uuid7(), "device_id": device_id, "learner_id": learner_id,
            "programme_id": programme_id, "type": type_, "payload": payload, "hlc": hlc}

def validate_shape(ev) -> str | None:
    """Returns an error string or None."""
    if not isinstance(ev, dict):
        return "not_object"
    for f in FIELDS:
        if f not in ev:
            return f"missing_{f}"
    if set(ev) - set(FIELDS):
        return "unknown_field"
    if ev["type"] not in EVENT_TYPES:
        return "bad_type"
    if not isinstance(ev["payload"], dict):
        return "bad_payload"
    for f in ("id", "device_id", "learner_id", "programme_id", "hlc", "sig"):
        if not isinstance(ev[f], str) or not ev[f]:
            return f"bad_{f}"
    try:
        parse_hlc(ev["hlc"])
    except Exception:
        return "bad_hlc"
    return None
