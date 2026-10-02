"""Versioned, signed course packs with item-level delta updates."""
import hashlib, json, time
from typing import Any
from sahakar_protocol import canonical, sign_bytes, verify_bytes

def _h(o): 
    return hashlib.sha256(canonical(o)).hexdigest()

def build_pack(course_id: str, version: int, title: Any, lessons: list, quiz: list, signer_id: str, signer_seed: str) -> dict:
    items = {f"lesson:{l['id']}": l for l in lessons}
    items.update({f"quiz:{q['id']}": q for q in quiz})
    items["meta"] = {"title": title, "course_id": course_id}
    manifest = {
        "course_id": course_id, 
        "version": version, 
        "signer_id": signer_id, 
        "published_at": int(time.time()),
        "item_hashes": {k: _h(v) for k, v in sorted(items.items())}
    }
    return {
        "manifest": manifest, 
        "manifest_sig": sign_bytes(canonical(manifest), signer_seed), 
        "items": items
    }

def verify_pack(pack: dict, pub: str) -> bool:
    m = pack.get("manifest", {})
    sig = pack.get("manifest_sig", "")
    if not verify_bytes(canonical(m), sig, pub):
        return False
    items = pack.get("items", {})
    return all(_h(items[k]) == h for k, h in m.get("item_hashes", {}).items() if k in items)

def delta(old: dict | None, new: dict) -> dict:
    """Only items whose hash changed/are new + removed keys. Manifest (signed) always included."""
    oh = old["manifest"]["item_hashes"] if old and "manifest" in old else {}
    nh = new["manifest"]["item_hashes"]
    return {
        "from_version": old["manifest"]["version"] if old and "manifest" in old else 0, 
        "to_version": new["manifest"]["version"],
        "manifest": new["manifest"], 
        "manifest_sig": new["manifest_sig"],
        "changed": {k: new["items"][k] for k, h in nh.items() if oh.get(k) != h}, 
        "removed": sorted(set(oh) - set(nh))
    }

def apply_delta(old: dict | None, d: dict, pub: str) -> dict:
    items = dict(old["items"]) if old and "items" in old else {}
    items.update(d.get("changed", {}))
    for k in d.get("removed", []): 
        items.pop(k, None)
    out = {"manifest": d["manifest"], "manifest_sig": d["manifest_sig"], "items": items}
    if not verify_pack(out, pub) or set(items) != set(d["manifest"]["item_hashes"]):
        raise ValueError("pack verification failed")
    return out
