# SahakarSetu Security & Privacy Architecture

## 1. Core Security Architecture
SahakarSetu enforces security at the protocol level using on-device cryptographic key pairs and signed append-only event logs.

### Key Principles:
1. **Per-Learner Cryptographic Identity**: Every trainee generates an Ed25519 key pair on-device at registration. The private key never leaves the learner's device.
2. **Event Signatures**: All learning actions (lesson completions, quiz attempts, attendance marks) are signed using the learner's private key before being ingested into the local log.
3. **Data Minimization**: QR Code certificate payloads carry ZERO Personally Identifiable Information (PII) such as full name, phone number, or Aadhaar. They contain only compact identifiers `{v, learner_id, course_id, issued_at, issuer_id}` + Ed25519 signature.
4. **Consent-Gated Visibility**: Learner credentials and skills are hidden from employers by default until explicitly shared via the "Skill Passport" consent toggle.
5. **Small-Group Aggregate Suppression (k-Anonymity)**: NCCT Admin reports suppress center/institution counts below configurable threshold \(k\) (default \(k=5\)) to prevent re-identification of trainees in small rural centers.

---

## 2. Dynamic Audit Trails
Hub and Cloud instances log all synchronization pushes, pulls, bundle imports, and signature rejections to an append-only `audit_logs` table.

---

## 3. Legal Compliance TODO
> [!TODO]
> **TODO for Production Deployment**: SahakarSetu currently implements data minimisation, consent toggles, and cryptographic verification for demonstration purposes. Before full commercial rollout across NCCT, VAMNICOM, RICMs, and ICMs, a formal Data Protection Impact Assessment (DPIA) must be completed to certify compliance with the **Digital Personal Data Protection (DPDP) Act 2023** of India, including explicit data fiduciary agreements and formal withdrawal of consent mechanisms.
