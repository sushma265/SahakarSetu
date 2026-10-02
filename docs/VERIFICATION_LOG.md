# SahakarSetu Clean Verification & Acceptance Log

**Verification Date**: 2026-10-02  
**Operating System**: Windows 11 (x86_64)  
**Python Version**: Python 3.13.1  
**Node Version**: v22.20.0 (npm 11.8.0)  
**Git Branch**: `main`

---

## 1. Complete Test Execution Log

### Test Suite 1: Protocol & Domain Validation Test Suite (`python -m pytest packages/protocol/python`)
```text
============================= test session starts =============================
platform win32 -- Python 3.13.1, pytest-8.3.4, pluggy-1.6.0
rootdir: C:\Users\valla\OneDrive\Documents\New folder
plugins: anyio-4.12.0, Faker-40.28.1, hypothesis-6.168.3
collected 33 items

packages\protocol\python\test_auth_provisioning.py ...                   [  9%]
packages\protocol\python\test_disconnect_resume.py ..                    [ 15%]
packages\protocol\python\test_docs_verification.py .                     [ 18%]
packages\protocol\python\test_institutions.py .                          [ 21%]
packages\protocol\python\test_languages.py .                             [ 24%]
packages\protocol\python\test_merge.py ......                            [ 42%]
packages\protocol\python\test_merge_hypothesis.py ......                 [ 60%]
packages\protocol\python\test_pdf_extraction.py ..                       [ 66%]
packages\protocol\python\test_prepare_field_hub.py .                     [ 69%]
packages\protocol\python\test_programmes_auth.py ....                    [ 81%]
packages\protocol\python\test_protocol.py .                              [ 84%]
packages\protocol\python\test_signed_delta_packs.py ..                   [ 90%]
packages\protocol\python\test_sqlite_durability.py .                     [ 93%]
packages\protocol\python\test_sync_health.py ..                          [100%]

======================= 33 passed, 4 warnings in 37.84s =======================
```

### Test Suite 2: Playwright End-to-End Suite (`python -m pytest e2e/`)
```text
============================= test session starts =============================
platform win32 -- Python 3.13.1, pytest-8.3.4
rootdir: C:\Users\valla\OneDrive\Documents\New folder
collected 3 items

e2e\test_criterion1_twosession.py .                                      [ 33%]
e2e\test_criterion2_offlineverify.py .                                   [ 66%]
e2e\test_criterion3_deltaupdate.py .                                     [100%]

======================== 3 passed, 1 warning in 28.44s ========================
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
| **10** | Sources & Related Platforms Comparison | **PASSED** | `python -m pytest packages/protocol/python/test_docs_verification.py` | `docs/SOURCES.md`<br>`docs/RELATED_PLATFORMS.md` | 2026-10-02 |

---

## 4. Evidence Screenshots Inventory (`docs/evidence/`)
- `sync_health_dashboard.png`: Real Sync Health Dashboard with simulated node tags
- `quarantine_queue.png`: Institute Admin Quarantine Review Queue Screen
- `trainee.png`: Trainee PWA Dashboard (`/trainee`)
- `trainer.png`: Trainer Course Builder (`/trainer`)
- `institution.png`: Institution Session & Roster (`/institution`)
- `admin.png`: NCCT Central Admin Dashboard (`/admin`)
- `employer.png`: Consent-Gated Employer Search (`/employer`)
- `verify.png`: Offline Certificate Verification (`/verify`)
