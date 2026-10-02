import json

def _check(o):
    if isinstance(o, float):
        raise ValueError("floats are not allowed in signed JSON; use integers (e.g. basis points)")
    if isinstance(o, dict):
        for k, v in o.items():
            if not isinstance(k, str):
                raise ValueError("keys must be strings")
            _check(v)
    elif isinstance(o, (list, tuple)):
        for v in o:
            _check(v)

def canonical(obj) -> bytes:
    """Canonical JSON: sorted keys, no whitespace, UTF-8, integers only."""
    _check(obj)
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False).encode("utf-8")
