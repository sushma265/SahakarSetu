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
- **Field Reality**: Over 1,500 off-campus cooperative management programmes (MDPs, Sectoral Diplomas) are conducted at remote village PACS (Primary Agricultural Credit Societies) where cellular network connectivity is zero or highly intermittent.
- **The Challenge**: Traditional cloud LMS platforms fail in zero-connectivity environments. Paper rosters lead to proxy attendance and unverified training certificates.
- **SahakarSetu Solution**: Treat training actions (enrolments, attendance, lesson progress, quiz attempts) as **append-only, cryptographic signed event logs** generated locally at edge field hubs without requiring internet access.

### Visual Artefact Reference
![Trainee Dashboard Offline Mode](file:///c:/Users/valla/OneDrive/Documents/New%20folder/docs/evidence/slides/c1_trainee_offline.png)

---

## Slide 2: Proposed Architecture & Sync Topology

### Core Pitch
- **Topology**: Trainee Device `-->` Portable Field Hub (Raspberry Pi at PACS venue) `-->` Regional Institute Node (RICM/ICM) `-->` NCCT Central Cloud Authority.
- **Offline-First Protocol**: Ed25519 asymmetric cryptography pairs embedded on trainee devices sign each event payload using Hybrid Logical Clock (`HLC`) timestamps.
- **Deterministic Merge**: Logs from multiple field hubs merge deterministically upstream when network connectivity is periodically restored—with zero event loss under forced network partitions.

### Visual Artefact Reference
![Sync Conflict Resolution](file:///c:/Users/valla/OneDrive/Documents/New%20folder/docs/evidence/slides/c1_sync_conflict.png)

---

## Slide 3: Offline Execution & Ingestion Domain Validation

### Core Pitch
- **Edge Storage**: Field Hub SQLite uses Write-Ahead Logging (`WAL`) with `synchronous = FULL` to guarantee durability against sudden venue power-cuts.
- **Domain Validation Rules**: Every incoming event is validated for enrolled registration, prerequisite completion, seat limits, and session time windows.
- **Quarantine Review Queue**: Deliberate out-of-window attempts (e.g. late night scans) are flagged as `QUARANTINED` with reason `OUT_OF_WINDOW`. They enter the Institute Admin Review Queue for human review without corrupting valid aggregate projections.

### Visual Artefact Reference
![Admin Review Queue](file:///c:/Users/valla/OneDrive/Documents/New%20folder/docs/evidence/slides/quarantine_queue.png)

---

## Slide 4: Empirical Benchmarks & Durability

### Core Pitch
- **High Throughput Log Merge**: Merging 1,000 fresh shuffled events takes **0.19 ms** (pure HLC ordering & ingestion without signature re-verification).
- **Cryptographic Signature Verification**: Ed25519 signature batch verification takes **105.85 ms** for 1,000 signatures (~0.1058 ms per cert in Python C-ext; 2.86 ms in V8 browser).
- **Bandwidth Reduction**: Delta updates compress course pack updates by **98.2%** (0.43 KB delta vs 24.42 KB full pack).
- **Test Evidence**: 34 protocol/unit test functions passed (including Hypothesis property tests running 1,000 generated event logs across commutativity, associativity, and idempotency).

### Visual Artefact Reference
![Sync Health Dashboard](file:///c:/Users/valla/OneDrive/Documents/New%20folder/docs/evidence/slides/sync_health_dashboard.png)

---

## Slide 5: System Limitations & Prototype Scope

### Core Pitch
- **Prototype Status**: Prototype for SIH26087 (not an official NCCT system). All course content is sample illustrative data.
- **Demo Role Headers**: Role switching uses demo headers (`X-User-Role`) for demonstration purposes. Real production authentication (passwords, OTP, OAuth/SAML) is explicitly noted as a future integration point.
- **Offline Verification**: Credentials contain Ed25519 signatures verifiable 100% offline; real-time revocation lists require online connectivity.

### Visual Artefact Reference
![Offline Certificate Verification](file:///c:/Users/valla/OneDrive/Documents/New%20folder/docs/evidence/slides/c2_verify_offline.png)
