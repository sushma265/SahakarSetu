"""Generates shared test vectors from the Python reference. TS must reproduce them byte-for-byte."""
import json, sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent.parent / "python"))
from sahakar_protocol import *
from sahakar_protocol.sign import sign_bytes

seed = b64u(bytes(range(32)))
pub = pubkey_from_seed(seed)
lid = learner_id_from_pubkey(pub)
evs = []
def mk(i, t, p, dev="dev-a", w=1000):
    return sign_event(make_event(dev, lid, "prog1", t, p, fmt_hlc(w + i, 0, dev), id_=f"00000000-0000-7000-8000-{i:012d}"), seed)
evs.append(mk(0, "LEARNER_REGISTERED", {"pubkey": pub, "display_name": "Asha", "institution_id": "inst1"}))
evs.append(mk(1, "LESSON_COMPLETED", {"course_id": "c1", "lesson_id": "l1", "pct": 50}))
evs.append(mk(2, "LESSON_COMPLETED", {"course_id": "c1", "lesson_id": "l1", "pct": 100}))
evs.append(mk(3, "QUIZ_ATTEMPT", {"course_id": "c1", "quiz_id": "q", "score_bp": 4000}))
evs.append(mk(4, "QUIZ_ATTEMPT", {"course_id": "c1", "quiz_id": "q", "score_bp": 8000}))
evs.append(mk(5, "ATTENDANCE_MARKED", {"session_id": "s1", "code": "AAAA1111", "method": "qr"}))
evs.append(mk(6, "ATTENDANCE_MARKED", {"session_id": "s1", "code": "BBBB2222", "method": "manual"}, dev="dev-b"))
evs.append(mk(7, "PROFILE_UPDATED", {"fields": {"city": "Guntur", "name_visible": False}}))
evs.append(mk(8, "PROFILE_UPDATED", {"fields": {"city": "Vijayawada"}}, dev="dev-b"))
evs.append(mk(9, "CERT_REQUESTED", {"course_id": "c1"}))
msg = canonical({"b": [1, {"z": "हिन्दी", "a": None}], "a": True})
out = {
  "canonical": {"input": {"b": [1, {"z": "हिन्दी", "a": None}], "a": True}, "expected": msg.decode()},
  "key": {"seed": seed, "pub": pub, "learner_id": lid},
  "raw_sig": {"msg": "hello", "sig": sign_bytes(b"hello", seed)},
  "events": evs,
  "projection": project(evs),
  "hlc": {"fmt": fmt_hlc(1700000000000, 7, "dev-a")},
}
pathlib.Path(__file__).parent.joinpath("vectors", "protocol.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
print("ok")
