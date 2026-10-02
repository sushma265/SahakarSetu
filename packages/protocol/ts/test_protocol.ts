import { readFileSync } from "node:fs";
import { resolve, dirname } from "node:path";
import { fileURLToPath } from "node:url";
import {
  canonical, fmtHlc, signBytes, pubFromSeed, learnerIdFromPub,
  verifyEvent, signEvent, project
} from "./index";

const __filename = fileURLToPath(import.meta.url);
const __dirname = dirname(__filename);
const vectorPath = resolve(__dirname, "../spec/vectors/protocol.json");

const V = JSON.parse(readFileSync(vectorPath, "utf8"));

function assert(cond: boolean, msg: string) {
  if (!cond) throw new Error("Assertion failed: " + msg);
}

console.log("[+] Running TS cross-language protocol test vectors...");

// 1. Canonical JSON
assert(canonical(V.canonical.input) === V.canonical.expected, "canonical json string match");

// 2. HLC format
assert(fmtHlc(1700000000000, 7, "dev-a") === V.hlc.fmt, "hlc string format match");

// 3. Key derivation & Learner ID
assert(pubFromSeed(V.key.seed) === V.key.pub, "pub key derivation match");
assert(learnerIdFromPub(V.key.pub) === V.key.learner_id, "learner id match");

// 4. Raw sig
assert(signBytes(new TextEncoder().encode("hello"), V.key.seed) === V.raw_sig.sig, "raw sig match");

// 5. Verification & re-signing
for (const e of V.events) {
  assert(verifyEvent(e, V.key.pub) === true, `event ${e.id} verification`);
  assert(signEvent(e, V.key.seed).sig === e.sig, `event ${e.id} re-signing`);
}

// 6. Tampered event
const tampered = { ...V.events[4], payload: { ...V.events[4].payload, score_bp: 10000 } };
assert(verifyEvent(tampered, V.key.pub) === false, "tampered event failure");

// 7. Projection equality
const projComputed = JSON.parse(JSON.stringify(project(V.events)));
assert(JSON.stringify(projComputed) === JSON.stringify(V.projection), "projection parity match");

console.log("[✓] All TS protocol test vectors passed successfully!");
