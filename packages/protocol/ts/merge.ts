import { Event, EventType, Projections, LearnerProfile, AttendanceRecord, QuizResultSummary, CourseProgressSummary, CertificateRecord } from './events';
import { verifyEventHex } from './crypto';
import { canonical } from './canonical';

export interface Ev { id: string; device_id: string; learner_id: string; programme_id: string; type: string; payload: any; hlc: string; sig: string }
const pick = (a: Ev, b: Ev) => (canonical(a) <= canonical(b) ? a : b);
const cmp = (a: string, b: string) => (a < b ? -1 : a > b ? 1 : 0);

/** Set-union keyed by id, canonical (hlc,id) order. Commutative, associative, idempotent. */
export function merge(...logs: Ev[][]): Ev[] {
  const d = new Map<string, Ev>();
  for (const log of logs) {
    if (!log) continue;
    for (const e of log) d.set(e.id, d.has(e.id) ? pick(d.get(e.id)!, e) : e);
  }
  return [...d.values()].sort((a, b) => cmp(a.hlc, b.hlc) || cmp(a.id, b.id));
}

export class EventLogTS {
  eventsById: Map<string, Event> = new Map();
  publicKeys: Map<string, string> = new Map();

  constructor(publicKeys?: Record<string, string>) {
    if (publicKeys) {
      Object.entries(publicKeys).forEach(([k, v]) => this.publicKeys.set(k, v));
    }
  }

  registerPublicKey(learnerId: string, publicKeyHex: string): void {
    this.publicKeys.set(learnerId, publicKeyHex);
  }

  async ingestEvent(event: Event, verifySig: boolean = true): Promise<{ ok: boolean; message: string }> {
    if (!event.id) {
      return { ok: false, message: 'Missing event id' };
    }

    if (this.eventsById.has(event.id)) {
      return { ok: true, message: 'Duplicate ignored (idempotent)' };
    }

    if (verifySig && event.learner_id && this.publicKeys.has(event.learner_id)) {
      const pubKey = this.publicKeys.get(event.learner_id)!;
      const valid = await verifyEventHex(event, pubKey);
      if (!valid) {
        return { ok: false, message: 'Invalid signature' };
      }
    }

    this.eventsById.set(event.id, event);
    return { ok: true, message: 'Ingested' };
  }

  async mergeEvents(events: Event[], verifySig: boolean = true): Promise<{ added: number; rejected: number }> {
    let added = 0;
    let rejected = 0;
    for (const ev of events) {
      const res = await this.ingestEvent(ev, verifySig);
      if (res.ok && res.message === 'Ingested') {
        added++;
      } else if (!res.ok) {
        rejected++;
      }
    }
    return { added, rejected };
  }

  getAllEventsSorted(): Event[] {
    const list = Array.from(this.eventsById.values());
    return list.sort((a, b) => {
      const hlcA = a.hlc || '0000000000000:00000:none';
      const hlcB = b.hlc || '0000000000000:00000:none';
      if (hlcA !== hlcB) {
        return hlcA.localeCompare(hlcB);
      }
      return (a.id || '').localeCompare(b.id || '');
    });
  }

  computeProjections(): Projections {
    const sorted = this.getAllEventsSorted();

    const learners: Record<string, LearnerProfile> = {};
    const courseProgress: Map<string, Set<string>> = new Map();
    const quizAttempts: Map<string, any[]> = new Map();
    const attendanceRecords: Map<string, Event[]> = new Map();
    const certificates: Record<string, CertificateRecord> = {};

    for (const ev of sorted) {
      const evType = ev.type;
      const learnerId = ev.learner_id;
      const payload = ev.payload || {};
      const hlcStr = ev.hlc || '';
      const deviceId = ev.device_id || '';

      if (evType === EventType.LEARNER_REGISTERED) {
        if (!learners[learnerId]) {
          learners[learnerId] = {
            learner_id: learnerId,
            name: payload.name || '',
            phone: payload.phone || '',
            institution_id: payload.institution_id || '',
            public_key: payload.public_key || '',
            fields_hlc: {}
          };
        }
      } else if (evType === EventType.PROFILE_UPDATED) {
        if (learners[learnerId]) {
          const profile = learners[learnerId];
          Object.entries(payload).forEach(([k, v]) => {
            const prev = profile.fields_hlc[k] || ['0', ''];
            const curr: [string, string] = [hlcStr, deviceId];
            if (curr[0] > prev[0] || (curr[0] === prev[0] && curr[1] >= prev[1])) {
              (profile as any)[k] = v;
              profile.fields_hlc[k] = curr;
            }
          });
        }
      } else if (evType === EventType.LESSON_COMPLETED) {
        const courseId = payload.course_id;
        const lessonId = payload.lesson_id;
        if (learnerId && courseId && lessonId) {
          const key = `${learnerId}:${courseId}`;
          if (!courseProgress.has(key)) {
            courseProgress.set(key, new Set());
          }
          courseProgress.get(key)!.add(lessonId);
        }
      } else if (evType === EventType.QUIZ_ATTEMPT) {
        const quizId = payload.quiz_id;
        if (learnerId && quizId) {
          const key = `${learnerId}:${quizId}`;
          if (!quizAttempts.has(key)) {
            quizAttempts.set(key, []);
          }
          quizAttempts.get(key)!.push({
            score: payload.score || 0,
            total: payload.total || 100,
            percentage: payload.percentage || 0,
            passed: Boolean(payload.passed),
            timestamp: ev.hlc,
            event_id: ev.id
          });
        }
      } else if (evType === EventType.ATTENDANCE_MARKED) {
        const sessionId = payload.session_id;
        if (learnerId && sessionId) {
          const key = `${learnerId}:${sessionId}`;
          if (!attendanceRecords.has(key)) {
            attendanceRecords.set(key, []);
          }
          attendanceRecords.get(key)!.push(ev);
        }
      } else if (evType === EventType.CERT_REQUESTED) {
        const certId = payload.certificate_id || ev.id;
        certificates[certId] = {
          certificate_id: certId,
          learner_id: learnerId,
          course_id: payload.course_id,
          programme_id: ev.programme_id,
          issued_at: payload.issued_at,
          issuer_id: payload.issuer_id || 'NCCT_HUB_01',
          qr_payload: payload.qr_payload,
          sig: ev.sig
        };
      }
    }

    const attendance: Record<string, AttendanceRecord> = {};
    attendanceRecords.forEach((recs, key) => {
      const sortedRecs = recs.sort((a, b) => (a.hlc || '').localeCompare(b.hlc || ''));
      const earliest = sortedRecs[0];
      const devices = Array.from(new Set(recs.map(r => r.device_id)));
      attendance[key] = {
        learner_id: earliest.learner_id,
        session_id: earliest.payload?.session_id,
        status: earliest.payload?.status || 'PRESENT',
        marked_at_hlc: earliest.hlc,
        device_id: earliest.device_id,
        event_id: earliest.id,
        total_claims: recs.length,
        has_conflict: devices.length > 1,
        conflicting_devices: devices
      };
    });

    const quiz_results: Record<string, QuizResultSummary> = {};
    quizAttempts.forEach((attempts, key) => {
      const [lId, qId] = key.split(':');
      let best = attempts[0];
      for (const a of attempts) {
        if (a.percentage > best.percentage) {
          best = a;
        }
      }
      quiz_results[key] = {
        learner_id: lId,
        quiz_id: qId,
        attempts_count: attempts.length,
        best_score: best.score,
        best_percentage: best.percentage,
        passed: attempts.some(a => a.passed),
        all_attempts: attempts
      };
    });

    const course_progress: Record<string, CourseProgressSummary> = {};
    courseProgress.forEach((lessonsSet, key) => {
      const [lId, cId] = key.split(':');
      const lessons = Array.from(lessonsSet);
      course_progress[key] = {
        learner_id: lId,
        course_id: cId,
        completed_lessons: lessons,
        count: lessons.length
      };
    });

    return {
      learners,
      course_progress,
      quiz_results,
      attendance,
      certificates,
      total_events: sorted.length
    };
  }
}
