import pytest
from sahakar_protocol import gen_keypair, pubkey_from_seed
from packages.protocol.python.packs import build_pack, verify_pack, delta, apply_delta

def test_signed_delta_packs_lifecycle():
    # 1. Generate keypair for publisher
    seed, pub = gen_keypair()
    
    # 2. Build Pack v1
    lessons_v1 = [
        {"id": "l1", "title": "PACS Digital Operations", "content": "Lesson 1 text"},
        {"id": "l2", "title": "Cooperative Accounting", "content": "Lesson 2 text"}
    ]
    quiz_v1 = [
        {"id": "q1", "q": "What is PACS?", "choices": ["Coop", "Bank"], "answer": 0}
    ]
    
    pack_v1 = build_pack("course_dfl", 1, "Digital Financial Literacy", lessons_v1, quiz_v1, "publisher_01", seed)
    assert verify_pack(pack_v1, pub) is True
    
    # 3. Build Pack v2 (Update quiz q1, add lesson l3)
    lessons_v2 = list(lessons_v1) + [{"id": "l3", "title": "Governance & Auditing", "content": "Lesson 3 text"}]
    quiz_v2 = [
        {"id": "q1", "q": "What is PACS?", "choices": ["Primary Agricultural Credit Society", "Bank"], "answer": 0}
    ]
    
    pack_v2 = build_pack("course_dfl", 2, "Digital Financial Literacy", lessons_v2, quiz_v2, "publisher_01", seed)
    assert verify_pack(pack_v2, pub) is True
    
    # 4. Compute Delta Update v1 -> v2
    delta_v1_v2 = delta(pack_v1, pack_v2)
    assert delta_v1_v2["from_version"] == 1
    assert delta_v1_v2["to_version"] == 2
    assert "lesson:l3" in delta_v1_v2["changed"]
    assert "quiz:q1" in delta_v1_v2["changed"]
    assert "lesson:l1" not in delta_v1_v2["changed"] # Unchanged item omitted from delta
    
    # 5. Apply Delta to Pack v1 -> Reconstructed Pack v2
    reconstructed = apply_delta(pack_v1, delta_v1_v2, pub)
    assert reconstructed["manifest"]["version"] == 2
    assert reconstructed["items"]["lesson:l3"]["title"] == "Governance & Auditing"
    assert verify_pack(reconstructed, pub) is True

    # 6. Tampered Delta Rejection Test
    tampered_seed, tampered_pub = gen_keypair()
    tampered_delta = dict(delta_v1_v2)
    tampered_delta["changed"] = dict(delta_v1_v2["changed"])
    tampered_delta["changed"]["quiz:q1"] = {"id": "q1", "q": "TAMPERED QUESTION", "choices": ["X"], "answer": 0}
    
    with pytest.raises(ValueError, match="pack verification failed"):
        apply_delta(pack_v1, tampered_delta, pub)

def test_tampered_manifest_signature_rejection():
    seed, pub = gen_keypair()
    pack = build_pack("c1", 1, "Title", [{"id": "l1"}], [], "pub1", seed)
    
    # Corrupt manifest signature
    pack["manifest_sig"] = "ffff" * 16
    assert verify_pack(pack, pub) is False
