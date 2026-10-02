import json
from pathlib import Path
from sahakar_protocol import (
    canonical, fmt_hlc, pubkey_from_seed, learner_id_from_pubkey,
    sign_bytes, verify_event, sign_event, project
)

VECTORS_PATH = Path(__file__).parent.parent / "spec" / "vectors" / "protocol.json"

def test_cross_language_vectors_python():
    with open(VECTORS_PATH, "r", encoding="utf-8") as f:
        V = json.load(f)

    # 1. Canonical JSON
    msg = canonical(V["canonical"]["input"]).decode("utf-8")
    assert msg == V["canonical"]["expected"]

    # 2. Key Derivation & Learner ID
    pub = pubkey_from_seed(V["key"]["seed"])
    assert pub == V["key"]["pub"]
    lid = learner_id_from_pubkey(pub)
    assert lid == V["key"]["learner_id"]

    # 3. Raw Sig
    sig = sign_bytes(V["raw_sig"]["msg"].encode("utf-8"), V["key"]["seed"])
    assert sig == V["raw_sig"]["sig"]

    # 4. Events verification & re-signing
    for ev in V["events"]:
        assert verify_event(ev, V["key"]["pub"]) is True
        re_signed = sign_event(ev, V["key"]["seed"])
        assert re_signed["sig"] == ev["sig"]

    # 5. Tampered event failure
    tampered = dict(V["events"][4])
    tampered["payload"] = dict(tampered["payload"])
    tampered["payload"]["score_bp"] = 10000
    assert verify_event(tampered, V["key"]["pub"]) is False

    # 6. Projection match
    proj = project(V["events"])
    assert proj == V["projection"]

    # 7. HLC formatting
    hlc_str = fmt_hlc(1700000000000, 7, "dev-a")
    assert hlc_str == V["hlc"]["fmt"]
