import base64, hashlib
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey, Ed25519PublicKey
from cryptography.hazmat.primitives import serialization
from cryptography.exceptions import InvalidSignature
from .canonical import canonical

def b64u(b: bytes) -> str:
    return base64.urlsafe_b64encode(b).rstrip(b"=").decode()

def unb64u(s: str) -> bytes:
    return base64.urlsafe_b64decode(s + "=" * (-len(s) % 4))

def pubkey_from_seed(seed_b64: str) -> str:
    k = Ed25519PrivateKey.from_private_bytes(unb64u(seed_b64))
    return b64u(k.public_key().public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw))

def gen_keypair():
    """Returns (seed_b64u, pub_b64u)."""
    k = Ed25519PrivateKey.generate()
    seed = k.private_bytes(serialization.Encoding.Raw, serialization.PrivateFormat.Raw, serialization.NoEncryption())
    return b64u(seed), pubkey_from_seed(b64u(seed))

def sign_bytes(msg: bytes, seed_b64: str) -> str:
    return b64u(Ed25519PrivateKey.from_private_bytes(unb64u(seed_b64)).sign(msg))

def verify_bytes(msg: bytes, sig_b64: str, pub_b64: str) -> bool:
    try:
        Ed25519PublicKey.from_public_bytes(unb64u(pub_b64)).verify(unb64u(sig_b64), msg)
        return True
    except (InvalidSignature, ValueError):
        return False

def _body(ev: dict) -> dict:
    return {k: v for k, v in ev.items() if k != "sig"}

def sign_event(ev: dict, seed_b64: str) -> dict:
    out = _body(ev)
    out["sig"] = sign_bytes(canonical(out), seed_b64)
    return out

def verify_event(ev: dict, pub_b64: str) -> bool:
    if not isinstance(ev.get("sig"), str):
        return False
    return verify_bytes(canonical(_body(ev)), ev["sig"], pub_b64)

def learner_id_from_pubkey(pub_b64: str) -> str:
    """Self-certifying learner id: one learner_id <-> exactly one public key."""
    return "ln_" + b64u(hashlib.sha256(unb64u(pub_b64)).digest())[:22]
