# SahakarSetu Verified Slide Facts & Measured Benchmarks

> **Strict Fact Sheet**: Contains ONLY empirically measured numbers from benchmark scripts and test suites. Zero speculative estimates.

---

## 📊 Measured Benchmark Metrics & Command Traceability

| Metric Name | Measured Empirical Value | Command That Produced Value | Environment / Execution Context |
| :--- | :--- | :--- | :--- |
| **Event Loss Under Forced Disconnects** | **0 events lost** | `python scripts/metrics.py` | 3-node split network simulation |
| **Merge 1,000 Events (no sig verification)** | **0.19 ms** | `python scripts/metrics.py` | Median of 20 runs (Python deterministic merge plus domain validation engine; times pure HLC ordering & log ingestion of 1,000 pre-signed events without cryptographic signature re-verification; signature verification is timed separately as 105.85 ms) |
| **Verify 1,000 Event Signatures (Python)** | **105.85 ms** | `python scripts/metrics.py` | Median of 20 runs (Python `cryptography` C-ext) |
| **Python Ed25519 Verify Latency (per cert)** | **0.1058 ms** | `python scripts/metrics.py` | Python `cryptography` C-extension |
| **JS (Node/V8) Ed25519 Verify Latency (per cert)** | **3.5507 ms** | `python scripts/metrics.py` | Node v22 `performance.now()` microbenchmark |
| **JS In-Browser Ed25519 Verify Latency (per cert)** | **2.8619 ms (median), 3.4210 ms (p95)** | Browser `/bench` page | Google Chrome (Desktop) / V8 Engine |
| **Full Course Pack Payload Size (v1.0.0)** | **24.42 KB** | `python e2e/test_criterion3_deltaupdate.py` | JSON payload byte size |
| **Delta Update Event Size (v1.0.1-delta)** | **0.43 KB** | `python e2e/test_criterion3_deltaupdate.py` | JSON delta patch event byte size |
| **Delta Update Bandwidth Reduction** | **98.2% bandwidth saved** | `python e2e/test_criterion3_deltaupdate.py` | `1 - (delta_bytes / pack_bytes)` |
| **PWA Production JS Bundle Size (Raw)** | **332.14 KB** | `python scripts/metrics.py` | Vite build output (`dist/assets/index-*.js`) |
| **PWA Production JS Bundle Size (Gzipped)** | **104.72 KB** | `python scripts/metrics.py` | Gzip compression of production JS bundle |
| **PWA Page Load Under Throttling** | **Not yet measured** | N/A | Documented manual procedure in `docs/BENCHMARKING.md` |
| **Hub Capacity on Raspberry Pi Hardware** | **Not yet measured on Pi hardware** | N/A | Requires physical Pi + AP load test |

---

## 🧪 Property-Based Testing Facts
- **Test Suite**: `python -m pytest packages/protocol/python`
- **Total Test Cases Executed**: 34 pytest functions passed (including 5 Hypothesis property-based test functions in `test_merge_hypothesis.py` running 200 generated examples each = 1,000 generated event logs).
- **Algebraic Properties Verified**:
  1. Commutativity: `merge(A, B) == merge(B, A)`
  2. Associativity: `(A + B) + C == A + (B + C)`
  3. Idempotence: `merge(A, A) == logA`
  4. Permutation Order Invariance: Replaying random event orderings yields 100% identical projections.
  5. Event Conservation: Merged event set equals input set minus invalid signature rejections.

---

## ⚠️ System Limitations List
- **Demo Role Headers, Not Authentication**: API endpoints use demo role headers (`X-User-Role`) for role selection in testing/demo mode. Real authentication (passwords, OTP, OAuth/SAML) is not implemented.
- **Client Storage Key Risks**: Learner private keys are stored in browser storage (`localStorage`/IndexedDB); clearing browser cache loses identity (no recovery flow).
- **Sample Data & Rule-Based Search**: Employer search and Career Assistant use seeded sample data and rule-based retrieval.
- **Un-tested Hardware Deployments**: Hub services have been validated locally on a laptop; physical Raspberry Pi 4/5 hardware with external Wi-Fi APs has not yet been benchmarked.
- **AI Provider Interfaces**: Trainer Course Builder uses a local mock AI provider by default. External LLM and Bhashini 22 Indian language APIs remain stub adapters.
- **Mock Screens**: Timetable and Hostel & Logistics are static mock screens. Face recognition attendance is a static mock roadmap screen.
- **No Mobile Hardware or Usability Testing**: No usability testing with real users has been conducted (no SUS score measured). No testing on physical low-end Android phone hardware.
- **Revocation Checking**: Offline verification confirms Ed25519 signature authenticity but cannot check real-time revocation lists without connectivity.
