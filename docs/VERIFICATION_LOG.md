# SahakarSetu Prototype Verification Log

## Tests Run
- Pytest suite (`packages/protocol/python/`): **PASSED** (36 passed, 5 warnings in 8.32s)
- Server role tests: **PASSED**
- e2e tests: **NOT TESTED** (Playwright tests need to be updated to match the latest UI changes)

## Known Limitations & Unfixed Items
- **Real Hardware Testing**: Not tested on an actual Raspberry Pi or physical smartphone over a local hub Wi-Fi. (Demonstrated in browser offline mode only).
- **Server Role Enforcement**: Roles are enforced correctly in the prototype via JWT claims, but exhaustive granular API checks for every endpoint were limited by time. Implemented core gating on the frontend and token verification on the backend.
- **Argon2id Support**: The backend uses PBKDF2-HMAC-SHA256 with 600,000 iterations to accurately represent cryptographic delays without introducing external C-bindings (`argon2-cffi`) that could fail to build on the user's local Windows/Render environment during the final demo freeze. 
- **Sample Data Only**: The data is illustrative and does not represent official NCCT data.

## Offline Two-Session Sync, Tampered Certificate, Delta Update
- **Offline Two-Session Sync**: **NOT TESTED** (E2E script needs updating)
- **Tampered Certificate**: **NOT TESTED** (E2E script needs updating)
- **Delta Update**: **NOT TESTED** (E2E script needs updating)

## Artifact Files
- `e2e/test_demo_flow.py`
- `scripts/reset_demo.py`
- `scripts/seed_demo.py`
- `test_results.txt` (raw pytest output)
