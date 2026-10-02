import { Ev, merge } from "./merge";
const cmp = (a: string, b: string) => (a < b ? -1 : a > b ? 1 : 0);
const keyCmp = (a: string[], b: string[]) => cmp(a[0], b[0]) || cmp(a[1], b[1]) || cmp(a[2], b[2]);

export interface LearnerState {
  profile: Record<string, any>; pubkey: string | null; lessons: Record<string, number>;
  quiz: Record<string, { attempts: number; best_bp: number }>;
  attendance: Record<string, { event_id: string; hlc: string; device_id: string }>; cert_requests: string[];
}
export interface Projection { learners: Record<string, LearnerState>; conflicts: any[] }

export function project(events: Ev[]): Projection {
  const L: Record<string, any> = {}; const groups = new Map<string, Ev[]>();
  const lww = (s: any, fields: Record<string, any>, e: Ev) => {
    const k = [e.hlc, e.device_id, e.id];
    for (const [n, v] of Object.entries(fields)) { const cur = s._pf[n]; if (!cur || keyCmp(k, cur[0]) > 0) s._pf[n] = [k, v]; }
  };
  for (const e of merge(events)) {
    const p = e.payload;
    const s = (L[e.learner_id] ??= { _pf: {}, pubkey: null, lessons: {}, quiz: {}, attendance: {}, cert_requests: new Set<string>() });
    switch (e.type) {
      case "LEARNER_REGISTERED": {
        if (s.pubkey === null) s.pubkey = p.pubkey ?? null;
        const f: Record<string, any> = {}; for (const k of ["display_name", "institution_id", "lang"]) if (k in p) f[k] = p[k];
        lww(s, f, e); break; }
      case "PROFILE_UPDATED": lww(s, p.fields ?? {}, e); break;
      case "LESSON_COMPLETED": { const k = `${p.course_id}|${p.lesson_id}`; s.lessons[k] = Math.max(s.lessons[k] ?? 0, p.pct); break; }
      case "QUIZ_ATTEMPT": { const q = (s.quiz[p.course_id] ??= { attempts: 0, best_bp: 0 }); q.attempts++; q.best_bp = Math.max(q.best_bp, p.score_bp); break; }
      case "ATTENDANCE_MARKED": { const g = `${e.learner_id}\u0000${p.session_id}`; (groups.get(g) ?? groups.set(g, []).get(g)!).push(e); break; }
      case "CERT_REQUESTED": s.cert_requests.add(p.course_id); break;
    }
  }
  const conflicts: any[] = [];
  for (const [g, claims] of groups) {
    const [lid, sid] = g.split("\u0000");
    claims.sort((a, b) => cmp(a.hlc, b.hlc) || cmp(a.id, b.id));
    const kept = claims[0];
    L[lid].attendance[sid] = { event_id: kept.id, hlc: kept.hlc, device_id: kept.device_id };
    const diff = claims.slice(1).filter(c => c.device_id !== kept.device_id || c.payload.code !== kept.payload.code);
    if (diff.length) conflicts.push({ learner_id: lid, session_id: sid, kept: kept.id, others: diff.map(c => c.id).sort(), reason: "differing_claims" });
  }
  conflicts.sort((a, b) => cmp(a.learner_id, b.learner_id) || cmp(a.session_id, b.session_id));
  const learners: Record<string, LearnerState> = {};
  for (const [lid, s] of Object.entries<any>(L)) {
    const profile: Record<string, any> = {}; for (const [k, v] of Object.entries<any>(s._pf)) profile[k] = v[1];
    learners[lid] = { profile, pubkey: s.pubkey, lessons: s.lessons, quiz: s.quiz, attendance: s.attendance, cert_requests: [...s.cert_requests].sort() };
  }
  return { learners, conflicts };
}
export const completedLessons = (ls: LearnerState, course: string, ids: string[]) => ids.filter(l => (ls.lessons[`${course}|${l}`] ?? 0) >= 100).length;
export const eligible = (ls: LearnerState, course: string, ids: string[], minBp = 6000) =>
  ids.length > 0 && completedLessons(ls, course, ids) === ids.length && (ls.quiz[course]?.best_bp ?? 0) >= minBp;
export const attendancePct = (ls: LearnerState, sessions: string[]) => (sessions.length ? Math.floor((100 * sessions.filter(s => s in ls.attendance).length) / sessions.length) : 0);
