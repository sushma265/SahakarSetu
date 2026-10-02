# SahakarSetu Architectural Assumptions & Trade-Offs

## 1. Scope & Research Basis
- **Treating Training as an Event Record**: In accordance with the prompt specification and 2026 research basis (Febrianty et al., Jurnal VARIDIKA 39(1)), learning actions (attendance, quiz attempts, lesson progress) are modeled as signed append-only events rather than volatile database state.
- **Novelty Claim Scope**: Peer-to-peer sync and local Pi hubs (such as Kolibri) are recognized standard approaches. The explicit novelty claim of SahakarSetu is:
  1. Formally specified, deterministic Conflict-Free Event Merge Protocol under zero connectivity.
  2. Compact Ed25519-verifiable credentials with zero PII.
  3. Integrated programme & cooperative personnel training record management.

---

## 2. Technical Assumptions
1. **Clock Synchronization**: Nodes generate HLC timestamps formatted as `<physical_ms>:<logical_counter>:<node_id>`. HLC guarantees causal ordering even if physical system clocks drift by several minutes.
2. **Offline Verification vs Real-Time Revocation**: Offline verification confirms authenticity via Ed25519 signature matching the issuer's public key. Revocation status can only be checked when online connectivity is restored.
3. **Database Fallbacks**: SQLite is used for lightweight execution on Raspberry Pi hubs and demonstration environments. PostgreSQL schema compatibility is preserved for cloud production deployment.
4. **Mock AI Provider Default**: Course Builder draft generation uses a zero-cost local mock AI provider by default so the system functions without API keys. Adapters for LLM APIs and Bhashini (22 Indian languages) are provided as extensible plug-ins.
5. **No Blockchain / AR / On-Device ML Training**: High-overhead technologies like blockchain, augmented reality, and on-device ML training are explicitly excluded to keep the software lightweight for low-cost Android phones and Raspberry Pi hubs.
