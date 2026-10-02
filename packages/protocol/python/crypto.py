import json
import time
import uuid
from typing import Dict, Any, Optional, Tuple
from cryptography.hazmat.primitives.asymmetric import ed25519
from cryptography.exceptions import InvalidSignature

def generate_uuidv7() -> str:
    """Generate a UUIDv7 (timestamp-ordered UUID)."""
    # 48-bit timestamp in milliseconds
    timestamp_ms = int(time.time() * 1000)
    rand_bytes = uuid.uuid4().bytes[6:]
    ts_bytes = timestamp_ms.to_bytes(6, byteorder='big')
    # Set version 7 and variant
    b = ts_bytes + rand_bytes
    b = bytearray(b)
    b[6] = (b[6] & 0x0f) | 0x70 # Version 7
    b[8] = (b[8] & 0x3f) | 0x80 # Variant RFC 4122
    return str(uuid.UUID(bytes=bytes(b)))


class HLC:
    """Hybrid Logical Clock timestamp."""
    def __init__(self, node_id: str, physical_ms: int = 0, logical_counter: int = 0):
        self.node_id = node_id
        self.physical_ms = physical_ms
        self.logical_counter = logical_counter

    @classmethod
    def now(cls, node_id: str, last_hlc: Optional['HLC'] = None) -> 'HLC':
        system_ms = int(time.time() * 1000)
        if last_hlc is None:
            return cls(node_id=node_id, physical_ms=system_ms, logical_counter=0)
        
        if system_ms > last_hlc.physical_ms:
            return cls(node_id=node_id, physical_ms=system_ms, logical_counter=0)
        elif system_ms == last_hlc.physical_ms:
            return cls(node_id=node_id, physical_ms=system_ms, logical_counter=last_hlc.logical_counter + 1)
        else:
            # System clock went backwards
            return cls(node_id=node_id, physical_ms=last_hlc.physical_ms, logical_counter=last_hlc.logical_counter + 1)

    @classmethod
    def update(cls, node_id: str, local_hlc: Optional['HLC'], remote_hlc: 'HLC') -> 'HLC':
        system_ms = int(time.time() * 1000)
        local_phys = local_hlc.physical_ms if local_hlc else 0
        local_cnt = local_hlc.logical_counter if local_hlc else 0
        
        max_phys = max(system_ms, local_phys, remote_hlc.physical_ms)
        
        if max_phys == local_phys and max_phys == remote_hlc.physical_ms:
            cnt = max(local_cnt, remote_hlc.logical_counter) + 1
        elif max_phys == local_phys:
            cnt = local_cnt + 1
        elif max_phys == remote_hlc.physical_ms:
            cnt = remote_hlc.logical_counter + 1
        else:
            cnt = 0
            
        return cls(node_id=node_id, physical_ms=max_phys, logical_counter=cnt)

    def to_str(self) -> str:
        return f"{self.physical_ms:013d}:{self.logical_counter:05d}:{self.node_id}"

    @classmethod
    def from_str(cls, s: str) -> 'HLC':
        parts = s.split(":", 2)
        return cls(physical_ms=int(parts[0]), logical_counter=int(parts[1]), node_id=parts[2])

    def __lt__(self, other: 'HLC') -> bool:
        if self.physical_ms != other.physical_ms:
            return self.physical_ms < other.physical_ms
        if self.logical_counter != other.logical_counter:
            return self.logical_counter < other.logical_counter
        return self.node_id < other.node_id

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, HLC):
            return False
        return (self.physical_ms, self.logical_counter, self.node_id) == (other.physical_ms, other.logical_counter, other.node_id)


def canonical_json(data: Dict[str, Any]) -> bytes:
    """Produce deterministic canonical JSON byte representation with sorted keys."""
    return json.dumps(data, sort_keys=True, separators=(',', ':'), ensure_ascii=False).encode('utf-8')


def generate_key_pair() -> Tuple[str, str]:
    """Generates Ed25519 private and public keys in hex format."""
    private_key = ed25519.Ed25519PrivateKey.generate()
    public_key = private_key.public_key()
    
    priv_hex = private_key.private_bytes_raw().hex()
    pub_hex = public_key.public_bytes_raw().hex()
    return priv_hex, pub_hex


def sign_event(event_dict: Dict[str, Any], private_key_hex: str) -> str:
    """Sign an event dictionary using Ed25519 private key."""
    # Exclude signature if present
    content_to_sign = {k: v for k, v in event_dict.items() if k != 'sig'}
    canonical_bytes = canonical_json(content_to_sign)
    
    private_bytes = bytes.fromhex(private_key_hex)
    private_key = ed25519.Ed25519PrivateKey.from_private_bytes(private_bytes)
    sig_bytes = private_key.sign(canonical_bytes)
    return sig_bytes.hex()


def verify_event(event_dict: Dict[str, Any], public_key_hex: str) -> bool:
    """Verify Ed25519 signature of an event dictionary."""
    if 'sig' not in event_dict or not event_dict['sig']:
        return False
    
    content_to_verify = {k: v for k, v in event_dict.items() if k != 'sig'}
    canonical_bytes = canonical_json(content_to_verify)
    
    try:
        public_bytes = bytes.fromhex(public_key_hex)
        public_key = ed25519.Ed25519PublicKey.from_public_bytes(public_bytes)
        public_key.verify(bytes.fromhex(event_dict['sig']), canonical_bytes)
        return True
    except (InvalidSignature, ValueError, Exception):
        return False
