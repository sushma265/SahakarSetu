# Comparative Analysis of Indian Educational & Training Platforms

> This document compares public features of Indian digital learning platforms based strictly on verified public documentation.

---

## 1. Platform Comparison Table

| Feature / Architecture Aspect | DIKSHA | iGOT Karmayogi | Skill India Digital | Training Management Portal | SahakarSetu (Proposed) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Primary Target Audience** | School Education (K-12, Teachers, Students) | Civil Servants & Government Officials | Vocational Trainees & Skill Seekers | Institutional Training Participants | Cooperative Sector Trainees & PACS Staff |
| **Offline Content Support** | **Yes** (Supports offline mobile playback & package downloads) | Online portal & app focus (*offline capabilities not found in public documentation*) | Online portal & app focus (*offline capabilities not found in public documentation*) | Online web portal focus (*offline capabilities not found in public documentation*) | **Yes** (Offline-first local hub & device storage) |
| **Edge Event Log Synchronization** | *Not found in public documentation* | *Not found in public documentation* | *Not found in public documentation* | *Not found in public documentation* | **Yes** (HLC & Ed25519 signed append-only event log) |
| **Offline Verifiable QR Credentials** | *Not found in public documentation* | Online certificate verification via portal | Online digital badge & certificate verification | Online certificate verification | **Yes** (Ed25519 offline verifiable QR payload) |
| **Privacy Threshold (k-Anonymity)** | *Not found in public documentation* | *Not found in public documentation* | *Not found in public documentation* | *Not found in public documentation* | **Yes** (Configurable k-anonymity suppression) |

---

## 2. Public Documentation Notes & Verification Statements

### DIKSHA (Digital Infrastructure for Knowledge Sharing)
- **Public Documentation**: DIKSHA is an initiative of the National Council of Educational Research and Training (NCERT), Ministry of Education.
- **Verified Capabilities**: DIKSHA explicitly **supports offline content playback** through the DIKSHA mobile application, allowing users to download textbook chapters and interactive content for offline viewing.

### iGOT Karmayogi
- **Public Documentation**: iGOT Karmayogi is managed by the Capacity Building Commission and DoPT for civil service capacity building.
- **Verified Capabilities**: Delivers competency-based online courses, learning pathways, and role-based training modules for government officials.

### Skill India Digital (SID)
- **Public Documentation**: Skill India Digital is managed by the Ministry of Skill Development and Entrepreneurship (MSDE) and NSDC.
- **Verified Capabilities**: Integrates skill training discovery, digital credentials, apprenticeship opportunities, and Aadhaar-based learner registration.

### Training Management Portal (NCCT / Government Portals)
- **Public Documentation**: Manages institutional training calendars, batch enrolment, and training management for cooperative personnel.

> **Verification Disclaimer**: In accordance with verified documentation standards, any feature not explicitly documented in official public user manuals or developer portals is noted as *"not found in public documentation"*. No platform is asserted to be unable to support a feature.
