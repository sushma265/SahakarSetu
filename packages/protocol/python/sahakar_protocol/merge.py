from .canonical import canonical

def _pick(a: dict, b: dict) -> dict:
    # Same id, different content can only be a bug/forgery. Pick deterministically (smaller canonical
    # bytes) so that merge stays commutative/associative/idempotent.
    return a if canonical(a) <= canonical(b) else b

def merge(*logs) -> list:
    """Set-union of event logs keyed by id, returned in canonical (hlc, id) order."""
    d = {}
    for log in logs:
        for e in log:
            d[e["id"]] = _pick(d[e["id"]], e) if e["id"] in d else e
    return sorted(d.values(), key=lambda e: (e["hlc"], e["id"]))
