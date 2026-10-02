# SahakarSetu Presentation Slide Deck Outline & Script (SIH26087)

> **Presentation Duration**: 3 Minutes  
> **Target Audience**: Jury / Technical Evaluators (Ministry of Cooperation & NCCT)  
> **System Status**: Prototype for SIH26087 (not an official NCCT system)

---

## 📸 Slide Deck Asset Index (`docs/evidence/slides/`)
- `docs/evidence/slides/c1_trainee_offline.png`
- `docs/evidence/slides/c1_sync_conflict.png`
- `docs/evidence/slides/c1_quiz.png`
- `docs/evidence/slides/c2_cert_qr.png`
- `docs/evidence/slides/c2_verify_offline.png`
- `docs/evidence/slides/c3_admin_aggregates.png`
- `docs/evidence/slides/quarantine_queue.png`
- `docs/evidence/slides/sync_health_dashboard.png`

---

## Slide 1: Problem Statement & Field Constraints

### Core Pitch
- **Field Reality**: Off-campus cooperative management programmes (MDPs, Sectoral Diplomas) are conducted at remote village PACS (Primary Agricultural Credit Societies) where cellular network connectivity is zero or highly intermittent.
- **The Challenge**: Traditional cloud LMS platforms fail in zero-connectivity environments. Paper rosters lead to proxy attendance and unverified training certificates.
- **SahakarSetu Solution**: Treat training actions (enrolments, attendance, lesson progress, quiz attempts) as **append-only, cryptographic signed event logs** generated locally at edge field hubs without requiring internet access.

### Visual Artefact Reference
![Trainee Dashboard Offline Mode](docs/evidence/slides/c1_trainee_offline.png)

---

## Slide 2: Proposed Architecture & Sync Topology

### Core Pitch
- **Topology**: Trainee Device `-->` Portable Field Hub (Raspberry Pi at PACS venue) `-->` Regional Institute Node (RICM/ICM) `-->` NCCT Central Cloud Authority.
- **Offline-First Protocol**: Ed25519 asymmetric cryptography pairs embedded on trainee devices sign each event payload using Hybrid Logical Clock (`HLC`) timestamps.
- **Deterministic Merge**: Logs from multiple field hubs merge deterministically upstream when network connectivity is periodically restored—with zero event loss under forced network partitions.

### Visual Artefact Reference
![Sync Conflict Resolution](docs/evidence/slides/c1_sync_conflict.png)

---

## Slide 3: Offline Execution & Ingestion Domain Validation

### Core Pitch
- **Edge Storage**: Field Hub SQLite uses WAL with synchronous=FULL; crash-recovery tested in simulation; not tested on a Raspberry Pi.
- **Domain Validation Rules**: Every incoming event is validated for enrolled registration, prerequisite completion, seat limits, and session time windows.
- **Quarantine Review Queue**: Deliberate out-of-window attempts (e.g. late night scans) are flagged as `QUARANTINED` with reason `OUT_OF_WINDOW`. They enter the Institute Admin Review Queue for human review without corrupting valid aggregate projections.

### Visual Artefact Reference
![Admin Review Queue](docs/evidence/slides/quarantine_queue.png)

---

## Slide 4: Empirical Benchmarks & Durability

### Core Pitch
- **High Throughput Log Merge**: Deterministic merge plus domain validation.
- **Cryptographic Signature Verification**: Ed25519 signature batch verification takes **105.85 ms** for 1,000 signatures (~0.1058 ms per cert in Python C-ext; 2.86 ms in V8 browser).
- **Bandwidth Reduction**: Delta updates compress course pack updates by **98.2%** (course pack v1 (24.42 KB) vs delta event (0.43 KB)).
- **Test Evidence**: Protocol/unit test functions passed (including property tests generating shuffled event logs across commutativity, associativity, and idempotency).

### Visual Artefact Reference
![Sync Health Dashboard](docs/evidence/slides/sync_health_dashboard.png)

---

## Slide 5: System Limitations & Prototype Scope

### Core Pitch
- **Prototype Status**: Prototype for SIH26087 (not an official NCCT system). All course content is sample illustrative data.
- **Authentication**: JWT token-based authentication is fully implemented with real role-gating in the UI and server-side route protection (401/403). Hashing uses PBKDF2-HMAC-SHA256 (600,000 iterations).
- **Offline Verification**: Credentials contain Ed25519 signatures verifiable entirely offline; real-time revocation lists require online connectivity.

### Visual Artefact Reference
![Offline Certificate Verification](docs/evidence/slides/c2_verify_offline.png)
