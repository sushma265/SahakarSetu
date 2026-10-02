"""All derived state. Pure functions of the event SET (order/duplicates irrelevant)."""
from .merge import merge

def _lww(state, fields, e):
    k = (e["hlc"], e["device_id"], e["id"])
    for name, val in fields.items():
        cur = state["_pf"].get(name)
        if cur is None or k > cur[0]:
            state["_pf"][name] = (k, val)

def project(events) -> dict:
    evs = merge(events)
    L, groups = {}, {}
    for e in evs:
        lid, t, p = e["learner_id"], e["type"], e["payload"]
        s = L.setdefault(lid, {"_pf": {}, "pubkey": None, "lessons": {}, "quiz": {}, "attendance": {}, "cert_requests": set()})
        if t == "LEARNER_REGISTERED":
            if s["pubkey"] is None:   # evs sorted by hlc: earliest registration wins
                s["pubkey"] = p.get("pubkey")
            _lww(s, {k: p[k] for k in ("display_name", "institution_id", "lang") if k in p}, e)
        elif t == "PROFILE_UPDATED":
            _lww(s, p.get("fields", {}), e)
        elif t == "LESSON_COMPLETED":
            key = f"{p['course_id']}|{p['lesson_id']}"
            s["lessons"][key] = max(s["lessons"].get(key, 0), p["pct"])
        elif t == "QUIZ_ATTEMPT":
            q = s["quiz"].setdefault(p["course_id"], {"attempts": 0, "best_bp": 0})
            q["attempts"] += 1
            q["best_bp"] = max(q["best_bp"], p["score_bp"])
        elif t == "ATTENDANCE_MARKED":
            groups.setdefault((lid, p["session_id"]), []).append(e)
        elif t == "CERT_REQUESTED":
            s["cert_requests"].add(p["course_id"])
    conflicts = []
    for (lid, sid), claims in groups.items():
        claims.sort(key=lambda e: (e["hlc"], e["id"]))
        kept, others = claims[0], claims[1:]
        L[lid]["attendance"][sid] = {"event_id": kept["id"], "hlc": kept["hlc"], "device_id": kept["device_id"]}
        diff = [c for c in others if c["device_id"] != kept["device_id"] or c["payload"].get("code") != kept["payload"].get("code")]
        if diff:
            conflicts.append({"learner_id": lid, "session_id": sid, "kept": kept["id"],
                              "others": sorted(c["id"] for c in diff), "reason": "differing_claims"})
    conflicts.sort(key=lambda c: (c["learner_id"], c["session_id"]))
    out = {}
    for lid, s in L.items():
        out[lid] = {"profile": {k: v[1] for k, v in s["_pf"].items()}, "pubkey": s["pubkey"], "lessons": s["lessons"],
                    "quiz": s["quiz"], "attendance": s["attendance"], "cert_requests": sorted(s["cert_requests"])}
    return {"learners": out, "conflicts": conflicts}

def completed_lessons(ls: dict, course_id: str, lesson_ids) -> int:
    return sum(1 for l in lesson_ids if ls["lessons"].get(f"{course_id}|{l}", 0) >= 100)

def eligible(ls: dict, course_id: str, lesson_ids, min_bp: int = 6000) -> bool:
    lesson_ids = list(lesson_ids)
    return (len(lesson_ids) > 0 and completed_lessons(ls, course_id, lesson_ids) == len(lesson_ids)
            and ls["quiz"].get(course_id, {}).get("best_bp", 0) >= min_bp)

def attendance_pct(ls: dict, session_ids) -> int:
    ids = list(session_ids)
    return 0 if not ids else (100 * sum(1 for s in ids if s in ls["attendance"])) // len(ids)
