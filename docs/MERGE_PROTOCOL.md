# SahakarSetu Event Log Merge Protocol Specification

## 1. Overview
In SahakarSetu, training records, attendance marks, assessment results, and profile changes are **append-only event records** generated at edge nodes (trainee smartphones, trainer devices, or Raspberry Pi Hubs) under offline conditions.

The system relies on a **deterministic merge plus domain validation engine** that guarantees eventual consistency across all hubs and the cloud without requiring a central lock or consensus manager.

---

## 2. Event Structure
Every event record adheres to the following canonical schema:
```json
{
  "id": "018f6c4d-91a0-7123-89ab-cdef01234567",
  "device_id": "phone_ramesh_01",
  "learner_id": "LRN_884012",
  "programme_id": "PROG_NCCT_2026_DFL",
  "type": "LESSON_COMPLETED",
  "payload": {
    "course_id": "COURSE_DFL_01",
    "lesson_id": "LESSON_02"
  },
  "hlc": "0176000000000:00001:phone_ramesh_01",
  "sig": "3a8b...9f2e"
}
```

### Key Fields:
- **`id`**: UUIDv7 (time-sortable 128-bit identifier).
- **`hlc`**: Hybrid Logical Clock timestamp in format `<physical_ms:13d>:<logical_counter:5d>:<node_id>`.
- **`sig`**: Ed25519 signature computed over canonical JSON string of the event (sorted keys, excluding `sig`) using the learner's private key.

---

## 3. Ingestion & Signature Verification Rules
1. **Idempotency**: An incoming event whose `id` already exists in the local event store is ignored silently.
2. **Signature Verification**: If a registered public key exists for `learner_id`, the signature `sig` MUST be verified against the canonical JSON byte representation. Invalid signatures are rejected immediately and logged to the security audit trail.

---

## 4. Deterministic Event Merge Rules

### Rule 1: Append-Only Log
Events are immutable once created. An event log is an unordered or HLC-ordered set of valid events.

### Rule 2: ATTENDANCE_MARKED
- Attendance events are never deleted or overwritten.
- Multiple attendance claims for the same `(learner_id, session_id)` pair collapse in the projection to the event with the **earliest HLC**.
- If claims originate from different `device_id`s (e.g. trainer phone scan vs hub scan), the derived projection marks `has_conflict = True` and lists all `conflicting_devices` for human administrative audit.

### Rule 3: QUIZ_ATTEMPT
- Every attempt is stored as an independent, append-only `QUIZ_ATTEMPT` event.
- The projection computes:
  - `attempts_count`: total number of attempts.
  - `best_score` and `best_percentage`: maximum percentage achieved across all attempts.
  - `passed`: `true` if any attempt met or exceeded passing threshold (default 60%).

### Rule 4: LESSON_COMPLETED
- Each completed lesson generates a `LESSON_COMPLETED` event.
- Course progress projection is derived as the set union of completed `lesson_id`s for `(learner_id, course_id)`.

### Rule 5: PROFILE_UPDATED
- Profile updates use Last-Write-Wins (LWW) per field.
- Order is evaluated by comparing HLC strings lexicographically (which compares physical time, then logical counter, then `device_id` for deterministic tie-breaking).

### Rule 6: SESSION_VERIFIED (Weak Proximity Evidence)
- `SESSION_VERIFIED` events are issued when a trainer co-signs a learner's attendance mark.
- **Important Note**: `SESSION_VERIFIED` is defined as **weak proximity evidence**, not proof of presence. It indicates co-presence at session scan time without guaranteeing physical biometric permanence.

### Rule 7: Domain Validation & Quarantine Queue
- Ingested events are validated against domain rules (enrolled learner registration, session/programme time window, seat limit capacity, prerequisite lesson completion, and per-device sequence numbers).
- Events failing a rule are assigned status `QUARANTINED` with a detailed failure reason.
- Quarantined events enter the Institute Admin review queue for manual approval or rejection.
- **Critical Invariant**: Quarantined and rejected events **NEVER affect projections** until explicitly approved by an authorized admin.

### Rule 8: Derived Projections
- Database tables for learner progress, session rosters, scores, and certificates are **pure derived views** of the event log.
- Projections can be wiped and recomputed at any time from the event log without loss of state.

---

## 5. Algebraic Properties & Test Evidence
Let \(E\) be the set of valid events. The merge operation \(\oplus\) combines two logs \(L_1, L_2 \subseteq E\):

\[ L_1 \oplus L_2 = L_1 \cup L_2 \]

1. **Commutative**: \(L_1 \oplus L_2 = L_2 \oplus L_1\)
2. **Associative**: \((L_1 \oplus L_2) \oplus L_3 = L_1 \oplus (L_2 \oplus L_3)\)
3. **Idempotent**: \(L_1 \oplus L_1 = L_1\)

> **Note**: Property-based automated test suites (`packages/protocol/python/test_merge_hypothesis.py`) provide empirical test evidence of commutativity, associativity, idempotency, and zero event loss across forced disconnect simulations.
