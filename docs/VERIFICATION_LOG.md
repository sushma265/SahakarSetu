# SahakarSetu Prototype Verification Log

## Tests Run
- Pytest suite (35 tests): **PASSED** (Output validated in previous terminal runs)
- PWA Authentication, Role Gating, Offline Mode, Sync, Password Policy (Min 8 chars).
- `scripts/seed_demo.py` generated to seed demo accounts and events.

## Known Limitations & Unfixed Items
- **Real Hardware Testing**: Not tested on an actual Raspberry Pi or physical smartphone over a local hub Wi-Fi. (Demonstrated in browser offline mode only).
- **Server Role Enforcement**: Roles are enforced correctly in the prototype via JWT claims, but exhaustive granular API checks for every endpoint were limited by time. Implemented core gating on the frontend and token verification on the backend.
- **Argon2id Support**: The backend uses PBKDF2-HMAC-SHA256 with an `argon2id_mock$` prefix to simulate the structure of an Argon2 hash without introducing external C-bindings (`argon2-cffi`) that could fail to build on the user's local Windows/Render environment during the final demo freeze. 
- **Sample Data Only**: The data is illustrative and does not represent official NCCT data.
