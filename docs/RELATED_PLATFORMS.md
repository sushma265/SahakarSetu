# Comparative Analysis of Indian Educational & Training Platforms

> This document compares public features of Indian digital learning platforms based strictly on public documentation.

---

## 1. Platform Comparison Table

| Feature / Architecture Aspect | DIKSHA | iGOT Karmayogi | Skill India Digital | Training Management Portal (Ministry of Panchayati Raj) | SahakarSetu (Proposed) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Primary Target Audience** | School Education (K-12, Teachers, Students) | Civil Servants & Government Officials | Vocational Trainees & Skill Seekers | Institutional Training Participants | Cooperative Sector Trainees & PACS Staff |
| **Offline Content Support** | **Yes** (Supports offline mobile playback & package downloads; source: `https://diksha.gov.in`) | not verified | not verified | not verified | **Yes** (Offline-first local hub & device storage) |
| **Edge Event Log Synchronization** | not verified | not verified | not verified | not verified | **Yes** (HLC & Ed25519 signed append-only event log) |
| **Offline Verifiable QR Credentials** | not verified | not verified | not verified | not verified | **Yes** (Ed25519 offline verifiable QR payload) |
| **Privacy Threshold (k-Anonymity)** | not verified | not verified | not verified | not verified | **Yes** (Configurable k-anonymity suppression) |

---

## 2. Public Documentation Notes & Capability Statements

### DIKSHA (Digital Infrastructure for Knowledge Sharing)
- **Source URL**: `https://diksha.gov.in`
- **Documented Capabilities**: DIKSHA explicitly **supports offline content playback** through the DIKSHA mobile application, allowing users to download textbook chapters and interactive content for offline viewing.

### iGOT Karmayogi
- **Capabilities**: not verified (no cited URL available).

### Skill India Digital (SID)
- **Capabilities**: not verified (no cited URL available).

### Training Management Portal (Ministry of Panchayati Raj)
- **Capabilities**: not verified (no cited URL available).

---

> **Documentation Disclaimer**: In accordance with documentation standards, any feature not explicitly documented in cited official public pages is marked as *"not verified"*.
