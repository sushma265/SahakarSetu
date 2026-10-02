# SahakarSetu (सहकारसेतु)
> **NCCT Verifiable Offline-First Training Platform** (SIH26087 — Ministry of Cooperation)

> [!NOTE]
> **Programme names, durations and institution lists were taken from ncct.ac.in on 2 Oct 2026 and may be outdated; confirm with NCCT.**
> All course content is **Sample data, illustrative**.
> Certificates are **programme completion records** for training record purposes and do not replace AICTE or Ministry-recognised diplomas.
> Integration with, or replacement of, the NCCT Institute Login or any government platform is **a possible integration point, not assessed**.

---

## 1. Overview & Proposed Topology
SahakarSetu treats all training activities (enrolments, attendance, lesson progress, assessments, credential issuance) as **append-only, cryptographic signed event logs** generated locally at edge field hubs without requiring internet access.

### SahakarSetu's Proposed Topology (not NCCT's existing IT architecture)
```
[Trainee Device] ──(Wi-Fi/Local)──> [Field Hub (Training Venue)] ──(Periodic Sync)──> [Institute Node (VAMNICOM, RICM or ICM)] ──(Central Sync)──> [NCCT Cloud]
```

---

## 2. Priority 3-Minute Demo Script

### Demo Scenario: 3-Day Sample MDP "PACS Operations (Illustrative Content)"
- **Delivery Mode**: `off_campus` at a village PACS venue running entirely on a portable Raspberry Pi field hub.

1. **Step 1: Prepare Field Hub (Online)**
   - The trainer runs `/api/hub/prepare` while online at RICM Chandigarh.
   - Verified checklist: Content packs, learner roster, Ed25519 public keys, 3-day MDP schedule, and storage capacity.
2. **Step 2: Day 1-2 Offline Learning & Attendance (Zero Internet)**
   - Trainee Ramesh Kumar completes Lesson 1 (*PACS Cashbook Accounting*) and submits the end-module assessment.
   - Attendance scanned and signed with Ed25519 signature locally on the hub.
3. **Step 3: Deliberately Out-of-Window Event & Quarantine Queue**
   - One attendance scan attempted outside the session time window (`mdp_day2_late_night`).
   - Domain validation at ingest flags the event and assigns status `QUARANTINED` with reason *"Event occurred outside valid session or programme window"*.
   - The quarantined event is placed in the NCCT Admin Quarantine Queue. It **never alters projections**.
4. **Step 4: Reconnect & Sync to Institute Node & NCCT Cloud**
   - The hub reconnects to the network and pushes events to the Institute Node (RICM Chandigarh) and NCCT Cloud Authority.
   - View the **Sync Health Dashboard** showing real-time node state, event log count, last sync HLC, and quarantined count (with extra nodes clearly tagged as `Simulated`).

---

## 3. Quick Start & Execution

### Demo Accounts
Use the following accounts to test the application's role-based access control (passwords are configured locally as shown):
- **Trainee:** `ramesh` (Password: `ramesh123`)
- **Trainer:** `trainer1` (Password: `trainer123`)
- **Institute Director:** `director_rcm_chd` (Password: `director123`)
- **NCCT Admin:** `admin` (Password: `admin123`)
- **Employer:** `employer1` (Password: `employer123`)
- **Sponsoring Organisation:** `sponsor1` (Password: `sponsor123`)

### Run Protocol Unit & Domain Validation Tests
```bash
$env:PYTHONPATH="."; pytest packages/protocol/python
```

### Run Offline Disconnect & Merge Simulation
```bash
python scripts/simulate_offline.py
```

### Start Services Locally
```bash
# Terminal 1: Hub Service (port 8000)
npm run start:hub

# Terminal 2: Cloud Service (port 8001)
npm run start:cloud

# Terminal 3: PWA Frontend (port 3000)
npm run dev:pwa
```

---

## 4. Key Architecture Invariants & Standards
- **Cryptographic Security**: Ed25519 signed event payloads with Hybrid Logical Clock (`HLC`) timestamps.
- **Domain Validation Engine**: Idempotent merge with strict domain validation (session windows, seat limits, prerequisites, sequence gap/duplicate detection).
- **Zero-Knowledge Auth & Provisioning**: Password hashes are NEVER replicated. Single-use enrolment codes (stored hashed) for first-login password creation on local hubs. Lost hub recovery via re-provisioning.
- **Key Re-Binding**: Trainer-approved `KEY_REBOUND` event audit-logged at the hub. No silent key recovery.
- **SQLite Durability**: Local Hub SQLite uses Write-Ahead Logging (`WAL`) with `synchronous = FULL`.

---

## 5. Prototype Notice & System Limitations
> **Prototype Statement**: SahakarSetu is a **prototype developed for SIH26087 (not an official NCCT system)**.
> **Authentication Notice**: The prototype implements a fully functional offline-first server-side authentication layer (JWT tokens, PBKDF2-HMAC-SHA256) suitable for demonstration. User sessions strictly enforce backend Role-Based Access Control (RBAC) via standard `Authorization: Bearer` headers. All API endpoints require valid, signed session tokens to proceed.

## Limitations (Prototype Constraints)
- **Hardware Testing:** While the PWA offline mode works, this has not been fully field-tested on a real phone connecting to a physical Raspberry Pi hub Wi-Fi access point.
- **Authentication:** Password hashing uses PBKDF2-HMAC-SHA256 (600,000 iterations) to avoid external C dependencies during the demo. 
- **Sample Data:** The application is loaded with generated sample data. The hosted demo contains no real NCCT data.
