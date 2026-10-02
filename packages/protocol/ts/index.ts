export * from "./canonical";
export * from "./hlc";
export * from "./sign";
export * from "./merge";
export * from "./projections";
export * from "./events";
export {
  generateUUIDv7,
  canonicalJSON,
  bytesToHex,
  hexToBytes,
  generateKeyPair,
  signEventHex,
  verifyEventHex
} from "./crypto";

export const EVENT_TYPES = ["LEARNER_REGISTERED", "LESSON_COMPLETED", "QUIZ_ATTEMPT", "ATTENDANCE_MARKED", "PROFILE_UPDATED", "CERT_REQUESTED"] as const;
