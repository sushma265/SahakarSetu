from typing import List, Dict, Any, Tuple, Set, Optional
from .crypto import HLC, verify_event
from .events import Event, EventType

class EventLog:
    """Append-only deterministic merge plus domain validation engine."""
    def __init__(self, public_keys: Optional[Dict[str, str]] = None):
        # map id -> dict representation of event
        self.events_by_id: Dict[str, Dict[str, Any]] = {}
        # Known public keys for learners: learner_id -> public_key_hex
        self.public_keys: Dict[str, str] = public_keys or {}
        # Quarantined events: event_id -> (event_dict, reason)
        self.quarantined_events: Dict[str, Tuple[Dict[str, Any], str]] = {}
        # Approved events explicitly passed by admin review
        self.approved_events: Set[str] = set()
        # Rejected events explicitly rejected by admin review
        self.rejected_events: Set[str] = set()
        # Per-device sequence tracking: device_id -> set of sequence numbers seen
        self.device_sequences: Dict[str, Set[int]] = {}

    def register_public_key(self, learner_id: str, public_key_hex: str):
        self.public_keys[learner_id] = public_key_hex

    def validate_domain_rules(self, event_dict: Dict[str, Any]) -> Tuple[bool, Optional[str]]:
        """Validate domain rules for ingest: session windows, seat limits, prerequisites, sequence numbers."""
        ev_type = event_dict.get("type")
        learner_id = event_dict.get("learner_id")
        payload = event_dict.get("payload", {})
        device_id = event_dict.get("device_id")
        
        # Check sequence numbers if provided
        seq_num = payload.get("sequence_number") or event_dict.get("sequence_number")
        if device_id and seq_num is not None:
            if device_id not in self.device_sequences:
                self.device_sequences[device_id] = set()
            if seq_num in self.device_sequences[device_id]:
                return False, f"Duplicate sequence number {seq_num} detected on device {device_id}"
            self.device_sequences[device_id].add(seq_num)

        # Rule 1: Enrolled learner check (unless it's learner registration or session metadata)
        if ev_type in (EventType.ATTENDANCE_MARKED.value, EventType.QUIZ_ATTEMPT.value, EventType.LESSON_COMPLETED.value, EventType.SESSION_VERIFIED.value):
            registered_learners = set(self.public_keys.keys())
            for ev in self.events_by_id.values():
                if ev.get("type") == EventType.LEARNER_REGISTERED.value:
                    registered_learners.add(ev.get("learner_id"))
            if learner_id not in registered_learners:
                return False, f"Learner '{learner_id}' is not enrolled/registered"

        # Rule 2: Session/programme window check
        if ev_type in (EventType.ATTENDANCE_MARKED.value, EventType.QUIZ_ATTEMPT.value, EventType.SESSION_VERIFIED.value):
            if payload.get("is_out_of_window") is True or payload.get("status") == "OUT_OF_WINDOW":
                return False, "Event occurred outside valid session or programme window"

        # Rule 3: Seat limits check
        if ev_type == EventType.ATTENDANCE_MARKED.value:
            session_id = payload.get("session_id")
            seat_limit = payload.get("seat_limit", 120)
            if session_id:
                current_att_count = sum(
                    1 for e in self.events_by_id.values()
                    if e.get("type") == EventType.ATTENDANCE_MARKED.value
                    and e.get("payload", {}).get("session_id") == session_id
                    and e.get("id") not in self.quarantined_events
                    and e.get("id") not in self.rejected_events
                )
                if current_att_count >= seat_limit:
                    return False, f"Seat limit ({seat_limit}) reached for session '{session_id}'"

        # Rule 4: Prerequisite lesson check
        if ev_type in (EventType.QUIZ_ATTEMPT.value, EventType.ATTENDANCE_MARKED.value):
            prereq = payload.get("prerequisite_lesson_id")
            if prereq:
                course_id = payload.get("course_id", "course_dfl")
                completed_lessons = set()
                for e in self.events_by_id.values():
                    if e.get("learner_id") == learner_id and e.get("type") == EventType.LESSON_COMPLETED.value:
                        if e.get("payload", {}).get("course_id") == course_id:
                            completed_lessons.add(e.get("payload", {}).get("lesson_id"))
                if prereq not in completed_lessons:
                    return False, f"Prerequisite lesson '{prereq}' not completed by learner"

        return True, None

    def ingest_event(self, event_dict: Dict[str, Any], verify_sig: bool = True) -> Tuple[bool, str]:
        """Ingest event with idempotency, signature validation, and domain rule checking."""
        event_id = event_dict.get("id")
        if not event_id:
            return False, "Missing event id"
        
        # Idempotency check
        if event_id in self.events_by_id:
            return True, "Duplicate ignored (idempotent)"

        # Signature verification if key is registered
        learner_id = event_dict.get("learner_id")
        ev_type = event_dict.get("type")
        payload = event_dict.get("payload", {})

        # If registration event has public_key in payload, register it
        if ev_type == EventType.LEARNER_REGISTERED.value and payload.get("public_key") and learner_id:
            self.register_public_key(learner_id, payload.get("public_key"))

        # Signature & Public Key verification
        if verify_sig and learner_id:
            if learner_id in self.public_keys:
                pub_key = self.public_keys[learner_id]
                if not verify_event(event_dict, pub_key):
                    return False, "Invalid signature"
            else:
                # Events whose learner has no registered public key must be quarantined with reason UNKNOWN_KEY
                self.events_by_id[event_id] = event_dict
                self.quarantined_events[event_id] = (event_dict, "UNKNOWN_KEY")
                return True, "Ingested with status QUARANTINED: UNKNOWN_KEY"

        # Check domain rules
        valid, reason = self.validate_domain_rules(event_dict)
        if not valid and reason:
            self.events_by_id[event_id] = event_dict
            self.quarantined_events[event_id] = (event_dict, reason)
            return True, f"Ingested with status QUARANTINED: {reason}"

        self.events_by_id[event_id] = event_dict
        return True, "Ingested"

    def approve_event(self, event_id: str) -> bool:
        """Approve a quarantined event."""
        if event_id in self.quarantined_events:
            del self.quarantined_events[event_id]
            self.approved_events.add(event_id)
            return True
        return False

    def reject_event(self, event_id: str) -> bool:
        """Reject a quarantined event."""
        if event_id in self.quarantined_events:
            del self.quarantined_events[event_id]
        self.rejected_events.add(event_id)
        return True

    def merge_events(self, events: List[Dict[str, Any]], verify_sig: bool = True) -> Tuple[int, int]:
        """Merge a list of external events into local log."""
        added = 0
        rejected = 0
        for ev in events:
            ok, msg = self.ingest_event(ev, verify_sig=verify_sig)
            if ok and "Ingested" in msg:
                added += 1
            elif not ok:
                rejected += 1
        return added, rejected

    def get_all_events_sorted(self) -> List[Dict[str, Any]]:
        """Return all events sorted deterministically by HLC, tie-break by event id."""
        def event_sort_key(ev: Dict[str, Any]):
            hlc_str = ev.get("hlc", "0000000000000:00000:none")
            return (hlc_str, ev.get("id", ""))
        
        return sorted(self.events_by_id.values(), key=event_sort_key)

    def compute_projections(self) -> Dict[str, Any]:
        """Recompute all projections deterministically from event log (ignoring quarantined & rejected events)."""
        sorted_events = self.get_all_events_sorted()
        
        learners: Dict[str, Dict[str, Any]] = {}
        course_progress: Dict[Tuple[str, str], Set[str]] = {}
        quiz_attempts: Dict[Tuple[str, str], List[Dict[str, Any]]] = {}
        attendance_records: Dict[Tuple[str, str], List[Dict[str, Any]]] = {}
        certificates: Dict[str, Dict[str, Any]] = {}
        verified_sessions: Dict[Tuple[str, str], Dict[str, Any]] = {}

        for ev in sorted_events:
            ev_id = ev.get("id")
            
            # Quarantined or rejected events NEVER affect projections
            if ev_id in self.rejected_events:
                continue
            if ev_id in self.quarantined_events and ev_id not in self.approved_events:
                continue

            ev_type = ev.get("type")
            learner_id = ev.get("learner_id")
            payload = ev.get("payload", {})
            hlc_str = ev.get("hlc", "")
            device_id = ev.get("device_id", "")

            if ev_type == EventType.LEARNER_REGISTERED.value:
                if learner_id not in learners:
                    learners[learner_id] = {
                        "learner_id": learner_id,
                        "name": payload.get("name", ""),
                        "phone": payload.get("phone", ""),
                        "institution_id": payload.get("institution_id", ""),
                        "public_key": payload.get("public_key", ""),
                        "fields_hlc": {}
                    }

            elif ev_type == EventType.KEY_REBOUND.value:
                if learner_id in learners and payload.get("new_public_key"):
                    learners[learner_id]["public_key"] = payload.get("new_public_key")
                    self.register_public_key(learner_id, payload.get("new_public_key"))

            elif ev_type == EventType.PROFILE_UPDATED.value:
                if learner_id in learners:
                    learner_profile = learners[learner_id]
                    fields_hlc = learner_profile.get("fields_hlc", {})
                    for k, v in payload.items():
                        prev_hlc = fields_hlc.get(k, ("0", ""))
                        curr_hlc = (hlc_str, device_id)
                        if curr_hlc >= prev_hlc:
                            learner_profile[k] = v
                            fields_hlc[k] = curr_hlc

            elif ev_type == EventType.LESSON_COMPLETED.value:
                course_id = payload.get("course_id")
                lesson_id = payload.get("lesson_id")
                if learner_id and course_id and lesson_id:
                    key = (learner_id, course_id)
                    if key not in course_progress:
                        course_progress[key] = set()
                    course_progress[key].add(lesson_id)

            elif ev_type == EventType.QUIZ_ATTEMPT.value:
                quiz_id = payload.get("quiz_id")
                if learner_id and quiz_id:
                    key = (learner_id, quiz_id)
                    if key not in quiz_attempts:
                        quiz_attempts[key] = []
                    quiz_attempts[key].append({
                        "score": payload.get("score", 0),
                        "total": payload.get("total", 100),
                        "percentage": payload.get("percentage", 0.0),
                        "passed": payload.get("passed", False),
                        "timestamp": ev.get("hlc"),
                        "event_id": ev.get("id")
                    })

            elif ev_type == EventType.ATTENDANCE_MARKED.value:
                session_id = payload.get("session_id")
                if learner_id and session_id:
                    key = (learner_id, session_id)
                    if key not in attendance_records:
                        attendance_records[key] = []
                    attendance_records[key].append(ev)

            elif ev_type == EventType.SESSION_VERIFIED.value:
                session_id = payload.get("session_id")
                if learner_id and session_id:
                    key = (learner_id, session_id)
                    verified_sessions[key] = {
                        "learner_id": learner_id,
                        "session_id": session_id,
                        "verified_by_trainer": payload.get("trainer_id"),
                        "evidence_type": "weak_proximity_evidence",
                        "verified_at_hlc": hlc_str
                    }

            elif ev_type == EventType.CERT_REQUESTED.value:
                cert_id = payload.get("certificate_id") or ev.get("id")
                certificates[cert_id] = {
                    "certificate_id": cert_id,
                    "learner_id": learner_id,
                    "course_id": payload.get("course_id"),
                    "programme_id": ev.get("programme_id"),
                    "issued_at": payload.get("issued_at"),
                    "issuer_id": payload.get("issuer_id", "NCCT_HUB_01"),
                    "qr_payload": payload.get("qr_payload"),
                    "sig": ev.get("sig")
                }

        # Derived attendance summary: collapse to earliest HLC, flag conflicts
        derived_attendance: Dict[str, Dict[str, Any]] = {}
        for (l_id, s_id), recs in attendance_records.items():
            recs_sorted = sorted(recs, key=lambda x: (x.get("hlc", ""), x.get("id", "")))
            earliest = recs_sorted[0]
            devices = set(r.get("device_id") for r in recs)
            has_conflict = len(devices) > 1
            
            key = f"{l_id}:{s_id}"
            is_verified = (l_id, s_id) in verified_sessions
            derived_attendance[key] = {
                "learner_id": l_id,
                "session_id": s_id,
                "status": earliest.get("payload", {}).get("status", "PRESENT"),
                "marked_at_hlc": earliest.get("hlc"),
                "device_id": earliest.get("device_id"),
                "event_id": earliest.get("id"),
                "total_claims": len(recs),
                "has_conflict": has_conflict,
                "conflicting_devices": list(devices),
                "is_verified": is_verified,
                "verification_evidence": "weak_proximity_evidence" if is_verified else None
            }

        # Derived quiz summary
        derived_quiz: Dict[str, Dict[str, Any]] = {}
        for (l_id, q_id), attempts in quiz_attempts.items():
            best_attempt = max(attempts, key=lambda x: x["percentage"])
            key = f"{l_id}:{q_id}"
            derived_quiz[key] = {
                "learner_id": l_id,
                "quiz_id": q_id,
                "attempts_count": len(attempts),
                "best_score": best_attempt["score"],
                "best_percentage": best_attempt["percentage"],
                "passed": any(a["passed"] for a in attempts),
                "all_attempts": attempts
            }

        # Derived course progress summary
        derived_progress: Dict[str, Dict[str, Any]] = {}
        for (l_id, c_id), lessons in course_progress.items():
            key = f"{l_id}:{c_id}"
            derived_progress[key] = {
                "learner_id": l_id,
                "course_id": c_id,
                "completed_lessons": list(lessons),
                "count": len(lessons)
            }

        return {
            "learners": learners,
            "course_progress": derived_progress,
            "quiz_results": derived_quiz,
            "attendance": derived_attendance,
            "certificates": certificates,
            "quarantined_count": len(self.quarantined_events),
            "rejected_count": len(self.rejected_events),
            "total_events": len(sorted_events)
        }
