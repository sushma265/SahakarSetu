from enum import Enum
from typing import Dict, Any, Optional
from pydantic import BaseModel, Field
from .crypto import generate_uuidv7, HLC, canonical_json, verify_event

class EventType(str, Enum):
    LEARNER_REGISTERED = "LEARNER_REGISTERED"
    LESSON_COMPLETED = "LESSON_COMPLETED"
    QUIZ_ATTEMPT = "QUIZ_ATTEMPT"
    ATTENDANCE_MARKED = "ATTENDANCE_MARKED"
    PROFILE_UPDATED = "PROFILE_UPDATED"
    CERT_REQUESTED = "CERT_REQUESTED"
    SESSION_OPENED = "SESSION_OPENED"
    SESSION_CLOSED = "SESSION_CLOSED"
    SESSION_VERIFIED = "SESSION_VERIFIED"
    KEY_REBOUND = "KEY_REBOUND"

class Event(BaseModel):
    id: str = Field(default_factory=generate_uuidv7)
    device_id: str
    learner_id: str
    programme_id: str
    type: EventType
    payload: Dict[str, Any]
    hlc: str
    sig: str

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "device_id": self.device_id,
            "learner_id": self.learner_id,
            "programme_id": self.programme_id,
            "type": self.type.value if isinstance(self.type, EventType) else str(self.type),
            "payload": self.payload,
            "hlc": self.hlc,
            "sig": self.sig
        }
