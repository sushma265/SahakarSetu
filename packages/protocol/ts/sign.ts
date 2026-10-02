import { ed25519 } from "@noble/curves/ed25519";
import { sha256 } from "@noble/hashes/sha256";
import { canonical } from "./canonical";

export function b64u(b: Uint8Array): string {
  let s = ""; for (const x of b) s += String.fromCharCode(x);
  return btoa(s).replace(/\+/g, "-").replace(/\//g, "_").replace(/=+$/, "");
}
export function unb64u(s: string): Uint8Array {
  const t = s.replace(/-/g, "+").replace(/_/g, "/") + "=".repeat((4 - (s.length % 4)) % 4);
  const r = atob(t); const o = new Uint8Array(r.length); for (let i = 0; i < r.length; i++) o[i] = r.charCodeAt(i); return o;
}
const enc = new TextEncoder();
export function genKeypair() { const seed = ed25519.utils.randomPrivateKey(); return { seed: b64u(seed), pub: b64u(ed25519.getPublicKey(seed)) }; }
export const pubFromSeed = (seed: string) => b64u(ed25519.getPublicKey(unb64u(seed)));
export const signBytes = (msg: Uint8Array, seed: string) => b64u(ed25519.sign(msg, unb64u(seed)));
export function verifyBytes(msg: Uint8Array, sig: string, pub: string): boolean {
  try { return ed25519.verify(unb64u(sig), msg, unb64u(pub)); } catch { return false; }
}
const body = (e: any) => { const { sig, ...r } = e; return r; };
export function signEvent<T extends object>(ev: T, seed: string): T & { sig: string } {
  const b = body(ev); return { ...b, sig: signBytes(enc.encode(canonical(b)), seed) };
}
export const verifyEvent = (ev: any, pub: string) => typeof ev.sig === "string" && verifyBytes(enc.encode(canonical(body(ev))), ev.sig, pub);
export const learnerIdFromPub = (pub: string) => "ln_" + b64u(sha256(unb64u(pub))).slice(0, 22);

export function uuid7(ms: number = Date.now()): string {
  const b = new Uint8Array(16); crypto.getRandomValues(b);
  let t = ms; for (let i = 5; i >= 0; i--) { b[i] = t % 256; t = Math.floor(t / 256); }
  b[6] = (b[6] & 0x0f) | 0x70; b[8] = (b[8] & 0x3f) | 0x80;
  const h = [...b].map(x => x.toString(16).padStart(2, "0")).join("");
  return `${h.slice(0, 8)}-${h.slice(8, 12)}-${h.slice(12, 16)}-${h.slice(16, 20)}-${h.slice(20)}`;
}
