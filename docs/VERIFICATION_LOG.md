# SahakarSetu Clean Verification & Acceptance Log

**Verification Date**: 2026-10-02  
**Operating System**: Windows 11 (x86_64)  
**Python Version**: Python 3.13.1  
**Node Version**: v22.20.0 (npm 11.8.0)  
**Git Branch**: `main`

---

## 1. Complete Test Execution Log

### Test Suite 1: Protocol, Domain Validation & Property Test Suite (`$env:PYTHONPATH="."; pytest packages/protocol/python`)
```text
============================= test session starts =============================
platform win32 -- Python 3.13.1, pytest-8.3.4, pluggy-1.6.0
rootdir: C:\Users\valla\OneDrive\Documents\New folder
plugins: anyio-4.12.0, Faker-40.28.1, hypothesis-6.168.3
collected 34 items

packages\protocol\python\test_auth_provisioning.py ...                   [  8%]
packages\protocol\python\test_disconnect_resume.py ..                    [ 14%]
packages\protocol\python\test_docs_files_exist.py .                      [ 17%]
packages\protocol\python\test_institutions.py .                          [ 20%]
packages\protocol\python\test_languages.py .                             [ 23%]
packages\protocol\python\test_merge.py ......                            [ 41%]
packages\protocol\python\test_merge_hypothesis.py ......                 [ 58%]
packages\protocol\python\test_pdf_extraction.py ..                       [ 64%]
packages\protocol\python\test_prepare_field_hub.py .                     [ 67%]
packages\protocol\python\test_programmes_auth.py ....                    [ 79%]
packages\protocol\python\test_protocol.py .                              [ 82%]
packages\protocol\python\test_signed_delta_packs.py ..                   [ 88%]
packages\protocol\python\test_sqlite_durability.py .                     [ 91%]
packages\protocol\python\test_sync_health.py ..                          [ 97%]
packages\protocol\python\test_unknown_key_order.py .                     [100%]

============================== warnings summary ===============================
services\hub\main.py:48
  C:\Users\valla\OneDrive\Documents\New folder\services\hub\main.py:48: DeprecationWarning: 
          on_event is deprecated, use lifespan event handlers instead.
services\cloud\main.py:46
  C:\Users\valla\OneDrive\Documents\New folder\services\cloud\main.py:46: DeprecationWarning: 
          on_event is deprecated, use lifespan event handlers instead.

-- Docs: https://docs.pytest.org/en/stable/how-to/capture-warnings.html
======================= 34 passed, 4 warnings in 55.43s =======================
```

### Test Suite 2: End-to-End Test Suite (`$env:PYTHONPATH="."; pytest e2e/`)
```text
============================= test session starts =============================
platform win32 -- Python 3.13.1, pytest-8.3.4, pluggy-1.6.0
rootdir: C:\Users\valla\OneDrive\Documents\New folder
plugins: anyio-4.12.0, Faker-40.28.1, hypothesis-6.168.3
collected 3 items

e2e\test_criterion1_twosession.py .                                      [ 33%]
e2e\test_criterion2_offlineverify.py .                                   [ 66%]
e2e\test_criterion3_deltaupdate.py .                                     [100%]

======================== 3 passed, 1 warning in 31.71s ========================
```

### Test Suite 3: 3-Day MDP Offline Simulation (`python scripts/simulate_offline.py`)
```text
===========================================================================
== SAHAKARSETU DEMO: 3-DAY SAMPLE MDP 'PACS OPERATIONS (ILLUSTRATIVE)' ==
== Venue: Off-campus PACS Venue on Portable Hub (RICM Chandigarh Node) ==
===========================================================================

[Day 1 & Day 2: Offline Field Learning on Portable Hub]
  [+] Learner Registered: Ramesh Kumar (learner_)
  [+] Day 1 Morning Attendance Marked
  [+] Day 1 Lesson Completed: PACS Cashbook Accounting (Sample data)
  [+] Day 2 Assessment Quiz Submitted: 100% (Passed)

[Out-of-Window Event Simulation]
  [!] Out-of-window attendance attempt: Ingested with status QUARANTINED: Event occurred outside valid session or programme window

[RECONNECT & SYNC TO INSTITUTE NODE (RICM CHANDIGARH) & NCCT CLOUD]

[PROJECTION & SYNC HEALTH SUMMARY]
  |- Active Total Ingested Events: 5
  |- Quarantined Queue Count: 1 (Quarantined events DO NOT affect projections)
  |- Quiz Pass Status: True

[SUCCESS] DEMO SIMULATION PASSED: Out-of-window event quarantined; projections clean!
===========================================================================
```

### Test Suite 4: Empirical Benchmarks (`python scripts/metrics.py`)
```text
Running SahakarSetu Empirical Metrics Benchmark Harness...

Execution Environment: Measured live on Windows host (Python 3.13, Node v22, V8 engine)

| Metric Name | Measured Empirical Value | Execution Note |
|---|---|---|
| Event loss under forced disconnects | 0 lost of 4558 events (910 link drops, 30 runs, equal=30/30) | Target: 0 lost |
| merge 1,000 events (fresh shuffled events) | 0.356 ms (median of 20 runs) | Python engine |
| verify 1,000 event signatures | 130.978 ms (median of 20 runs) | Python Ed25519 C-ext |
| Python Ed25519 verify latency (per cert) | 0.1310 ms | Python cryptography |
| Pack v1 payload size | 4.57 KB (4684 B) | UTF-8 canonical JSON bytes |
| Pack v2 payload size | 5.17 KB (5292 B) | UTF-8 canonical JSON bytes |
| Delta update payload size | 1.70 KB (1736 B) | 32.8% of v2 |
| PWA /bench in-browser page | Retained and available at /bench | Measured live in browser runtime |
```

---

## 2. Hardware Power-Cut Testing Note
- **Real power-cut testing on a Raspberry Pi**: **not tested** (simulated via WAL + synchronous FULL crash recovery test in `test_sqlite_durability.py`).

---

## 3. Acceptance Criteria Status & Evidence Artefacts Log

| # | Feature / Criterion | Status | Verification Command | Artefact Path(s) | Date |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **1** | Institution Model & Seed | **PASSED** | `python -m pytest packages/protocol/python/test_institutions.py` | `packages/protocol/python/institutions.py` | 2026-10-02 |
| **2** | Programmes, Workflow & Auth | **PASSED** | `python -m pytest packages/protocol/python/test_programmes_auth.py` | `packages/protocol/python/programmes.py` | 2026-10-02 |
| **3** | Sync Health Dashboard | **PASSED** | `python -m pytest packages/protocol/python/test_sync_health.py` | `docs/evidence/sync_health_dashboard.png` | 2026-10-02 |
| **4** | Domain Validation & Quarantine Queue | **PASSED** | `python -m pytest packages/protocol/python/test_merge_hypothesis.py` | `docs/evidence/quarantine_queue.png` | 2026-10-02 |
| **5** | Auth & Provisioning (No Password Sync) | **PASSED** | `python -m pytest packages/protocol/python/test_auth_provisioning.py` | `packages/protocol/python/auth.py` | 2026-10-02 |
| **6** | Prepare Field Hub Offline Flow | **PASSED** | `python -m pytest packages/protocol/python/test_prepare_field_hub.py` | `packages/protocol/python/test_prepare_field_hub.py` | 2026-10-02 |
| **7** | Languages (English & Hindi i18n) | **PASSED** | `python -m pytest packages/protocol/python/test_languages.py` | `apps/pwa/src/i18n/LanguageContext.tsx` | 2026-10-02 |
| **8** | 3-Day MDP Demo & Disclaimers | **PASSED** | `python scripts/simulate_offline.py` | `README.md`<br>`scripts/simulate_offline.py` | 2026-10-02 |
| **9** | SQLite WAL Durability & Crash Recovery | **PASSED** | `python -m pytest packages/protocol/python/test_sqlite_durability.py` | `packages/protocol/python/test_sqlite_durability.py` | 2026-10-02 |
| **10** | Documentation Files Existence | **PASSED** | `python -m pytest packages/protocol/python/test_docs_files_exist.py` | `docs/SOURCES.md`<br>`docs/RELATED_PLATFORMS.md` | 2026-10-02 |
| **11** | Offline Two-Session Sync (Criterion 1) | **PASSED** | `python -m pytest e2e/test_criterion1_twosession.py` | `docs/evidence/c1_sync_conflict.png` | 2026-10-02 |
| **12** | Tampered Certificate Verification (Criterion 2) | **PASSED** | `python -m pytest e2e/test_criterion2_offlineverify.py` | `docs/evidence/c2_tampered_payload.png` | 2026-10-02 |
| **13** | Delta Update Bandwidth Reduction (Criterion 3) | **PASSED** | `python -m pytest e2e/test_criterion3_deltaupdate.py` | `docs/evidence/bench.png` | 2026-10-02 |
| **14** | Merge Property-Based Tests (Hypothesis) | **PASSED** | `python -m pytest packages/protocol/python/test_merge_hypothesis.py` | `packages/protocol/python/test_merge_hypothesis.py` | 2026-10-02 |
| **15** | Unknown Key Arrival Order & Quarantine Handling | **PASSED** | `python -m pytest packages/protocol/python/test_unknown_key_order.py` | `packages/protocol/python/test_unknown_key_order.py` | 2026-10-02 |

---

## 4. Evidence Screenshots Inventory (`docs/evidence/`)
- `sync_health_dashboard.png`: Real Sync Health Dashboard with simulated node tags (full-page)
- `quarantine_queue.png`: Institute Admin Quarantine Review Queue Screen (event, reason, approve/reject buttons)
- `trainee.png`: Trainee PWA Dashboard (`/trainee`)
- `trainer.png`: Trainer Course Builder (`/trainer`)
- `institution.png`: Institution Session & Roster (`/institution`)
- `admin.png`: NCCT Central Admin Dashboard (`/admin`)
- `employer.png`: Consent-Gated Employer Search (`/employer`)
- `verify.png`: Offline Certificate Verification (`/verify`)
