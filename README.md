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

---

## 6. Detailed Role Workflows

### NCCT Admin
- **Role Purpose:** System-wide authority over institutes, programmes, and global configurations.
- **Workflow:**
  - **Program Management:** Creates and publishes central Management Development Programmes (MDPs) and certification standards.
  - **Institute Oversight:** Approves newly registered Institute Directors and allocates training capacity.
  - **Sync Health & Quarantine Management:** Monitors global Sync Health across all field hubs. Resolves `QUARANTINED` events (e.g., late attendance scans, invalid signatures) by reviewing them and selecting "Approve" (forces ingestion) or "Reject" (discards the invalid event).
  - **Analytics:** Accesses high-level projections for national training impact.

### Institute Director
- **Role Purpose:** Manages training execution at a specific regional institute (e.g., RICM, VAMNICOM).
- **Workflow:**
  - **Trainer Management:** Approves pending trainer registrations.
  - **Scheduling:** Schedules specific instances of NCCT-approved programmes at various field locations.
  - **Hub Assignment:** Authorizes Field Hubs (like Raspberry Pis) to conduct offline sessions.
  - **Local Oversight:** Tracks progress of batches executed under their institute's purview. Approves/Rejects trainee certificates if manual review is flagged.

### Trainer
- **Role Purpose:** On-the-ground facilitator for offline training sessions.
- **Workflow:**
  - **Preparation (Online):** Connects the Field Hub to the internet before travel. Hits `/api/hub/prepare` to download the specific offline content pack, learner roster, and required cryptographic keys for a scheduled batch.
  - **Execution (Offline):** Travels to remote village (e.g., PACS). Sets up the Field Hub Wi-Fi. Facilitates the session locally.
  - **Attendance & Overrides:** Scans trainee attendance and optionally approves key-rebinding if a trainee loses their device credentials.
  - **Sync (Online):** Upon returning to internet connectivity, triggers the sync to push all locally signed event logs up to the Institute Node and Cloud.

### Trainee
- **Role Purpose:** The primary learner participating in NCCT programmes.
- **Workflow:**
  - **Registration & Setup:** Connects to the local Field Hub Wi-Fi at the training venue. Uses a single-use provisioning code to securely set up their local account.
  - **Offline Learning:** Accesses the course material, watches videos, and completes interactive assessments served 100% locally from the Field Hub.
  - **Progress Tracking:** Submits quizzes and attendance markers. All actions are cryptographically signed locally as events (e.g., `LESSON_COMPLETED`, `ATTENDANCE_SCANNED`).
  - **Certification:** Earns a verifiable offline certificate (Skill Passport) upon fulfilling all programme criteria.

### Employer & Sponsoring Organisation
- **Role Purpose:** External entities validating the skills and completion records of trainees.
- **Workflow:**
  - **Search & Hire:** Searches for potential hires based on validated skill passports (only if the trainee has granted explicit consent).
  - **Verification:** Uses the decentralized validation tool to verify cryptographic signatures on a candidate's certificate. The tool flags tampered records without relying on continuous central server lookups.

---

## 7. In-Depth Architecture and Working Mechanics

SahakarSetu is built on a distributed, offline-first architecture to address connectivity challenges in rural India.

### Dual-Service Architecture
The platform is split into two distinct, symmetric services:
1. **The Cloud / Institute Node (`services/cloud`)**: The central authority hosted on the internet (e.g., NCCT datacenters). It holds the master state, processes quarantine queues, and provides global analytics.
2. **The Field Hub (`services/hub`)**: A portable edge server (e.g., Raspberry Pi) deployed to villages. It acts as an autonomous local cloud, serving the progressive web app (PWA) and API without internet.

### Event Sourcing & Hybrid Logical Clocks (HLC)
State is not mutated directly via CRUD operations. Instead, every action is an **Event Log**.
- **Cryptographic Signatures:** Every event (attendance, quiz completion) is signed using Ed25519 cryptography at the source.
- **HLC Timestamps:** To guarantee strict ordering without a synchronized internet clock, the system uses Hybrid Logical Clocks. This ensures causality is preserved even when devices are disconnected for weeks.
- **Append-Only Logs:** Event logs are strictly append-only. They are accumulated in local SQLite Write-Ahead Logs (`WAL`) configured with `synchronous = FULL` to guarantee durability against power failures in rural areas.

### Synchronization & Domain Validation
When a Field Hub regains internet access, it initiates a **Periodic Sync**.
- **Idempotent Merge:** The Cloud Node ingests the event payload. The sync is idempotent, meaning duplicate sync attempts will gracefully ignore already-processed events.
- **Domain Validation Engine:** During ingestion, the Cloud Node runs strict validation rules (e.g., "Did this attendance scan occur within the scheduled 3-day window?"). 
- **Quarantine Queue:** If an event violates a domain rule (e.g., delayed scan, tampering), it is not discarded immediately. It is placed in a `QUARANTINED` state. It will not reflect in the trainee's progress until an NCCT Admin manually reviews and forces the approval.

### Authentication & Zero-Knowledge Provisioning
- **Local Hashing:** The Cloud never knows a trainee's password. Password hashes (`PBKDF2-HMAC-SHA256` with 600,000 iterations) are generated and stored exclusively on the Field Hub during offline provisioning.
- **Single-Use Codes:** Trainees are provisioned using secure, one-time enrollment codes. 
- **Role-Based Access Control (RBAC):** All endpoints are secured behind standard JWT Bearer token authentication, which deeply integrates with server-side role validation to restrict high-privilege actions (like Admin approvals) to authorized accounts.
