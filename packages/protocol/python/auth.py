import hashlib
import os
import time
from typing import Dict, Any, Tuple, Optional

# In-memory rate limiting store: ip/identifier -> list of timestamps
_RATE_LIMIT_STORE: Dict[str, list] = {}

def hash_enrolment_code(code: str) -> str:
    """Hash single-use enrolment code for secure local hub storage."""
    return hashlib.sha256(f"SAHAKAR_ENROL_SALT_{code.strip()}".encode('utf-8')).hexdigest()

def hash_password_local(password: str, salt: Optional[bytes] = None) -> Tuple[str, str]:
    """
    Hash password locally on hub using PBKDF2-HMAC-SHA256 digest with 600000 iterations.
    Password hashes stay ONLY on local hub and are NEVER replicated to cloud.
    """
    if salt is None:
        salt = os.urandom(16)
    salt_hex = salt.hex()
    pwd_hash = hashlib.pbkdf2_hmac('sha256', password.encode('utf-8'), salt, 600000).hex()
    return f"pbkdf2_sha256${salt_hex}${pwd_hash}", salt_hex

def verify_password_local(password: str, stored_hash: str) -> bool:
    try:
        parts = stored_hash.split("$")
        if len(parts) != 3:
            return False
        _, salt_hex, pwd_hash = parts
        salt = bytes.fromhex(salt_hex)
        check_hash = hashlib.pbkdf2_hmac('sha256', password.encode('utf-8'), salt, 600000).hex()
        return check_hash == pwd_hash
    except Exception:
        return False

def check_rate_limit(identifier: str, max_requests: int = 10, window_sec: int = 60) -> bool:
    """Enforce rate limiting on auth & provisioning endpoints."""
    now = time.time()
    timestamps = _RATE_LIMIT_STORE.get(identifier, [])
    # Filter out timestamps outside window
    timestamps = [t for t in timestamps if now - t < window_sec]
    if len(timestamps) >= max_requests:
        _RATE_LIMIT_STORE[identifier] = timestamps
        return False
    timestamps.append(now)
    _RATE_LIMIT_STORE[identifier] = timestamps
    return True
