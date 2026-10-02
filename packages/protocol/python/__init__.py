import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from sahakar_protocol import (
    canonical, HLC, fmt_hlc, parse_hlc, b64u, unb64u,
    pubkey_from_seed, gen_keypair, sign_bytes, verify_bytes,
    sign_event, verify_event, learner_id_from_pubkey, EVENT_TYPES,
    make_event, validate_shape, uuid7, merge, project,
    completed_lessons, eligible, attendance_pct
)

# Backward compatibility wrappers for base codebase
from .crypto import (
    HLC as HLC_Base, canonical_json, generate_key_pair,
    generate_uuidv7, sign_event as sign_event_legacy,
    verify_event as verify_event_legacy
)
from .events import Event, EventType
from .merge import EventLog

__all__ = [
    "canonical", "HLC", "fmt_hlc", "parse_hlc", "b64u", "unb64u",
    "pubkey_from_seed", "gen_keypair", "sign_bytes", "verify_bytes",
    "sign_event", "verify_event", "learner_id_from_pubkey", "EVENT_TYPES",
    "make_event", "validate_shape", "uuid7", "merge", "project",
    "completed_lessons", "eligible", "attendance_pct",
    "canonical_json", "generate_key_pair", "generate_uuidv7",
    "Event", "EventType", "EventLog"
]
