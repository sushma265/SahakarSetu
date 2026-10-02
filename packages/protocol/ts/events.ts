export enum EventType {
  LEARNER_REGISTERED = 'LEARNER_REGISTERED',
  LESSON_COMPLETED = 'LESSON_COMPLETED',
  QUIZ_ATTEMPT = 'QUIZ_ATTEMPT',
  ATTENDANCE_MARKED = 'ATTENDANCE_MARKED',
  PROFILE_UPDATED = 'PROFILE_UPDATED',
  CERT_REQUESTED = 'CERT_REQUESTED'
}

export interface Event {
  id: string;
  device_id: string;
  learner_id: string;
  programme_id: string;
  type: EventType | string;
  payload: Record<string, any>;
  hlc: string;
  sig: string;
}

export interface LearnerProfile {
  learner_id: string;
  name: string;
  phone: string;
  institution_id: string;
  public_key: string;
  fields_hlc: Record<string, [string, string]>; // field -> [hlc, device_id]
}

export interface AttendanceRecord {
  learner_id: string;
  session_id: string;
  status: string;
  marked_at_hlc: string;
  device_id: string;
  event_id: string;
  total_claims: number;
  has_conflict: boolean;
  conflicting_devices: string[];
}

export interface QuizResultSummary {
  learner_id: string;
  quiz_id: string;
  attempts_count: number;
  best_score: number;
  best_percentage: number;
  passed: boolean;
  all_attempts: Array<{
    score: number;
    total: number;
    percentage: number;
    passed: boolean;
    timestamp: string;
    event_id: string;
  }>;
}

export interface CourseProgressSummary {
  learner_id: string;
  course_id: string;
  completed_lessons: string[];
  count: number;
}

export interface CertificateRecord {
  certificate_id: string;
  learner_id: string;
  course_id: string;
  programme_id: string;
  issued_at: string;
  issuer_id: string;
  qr_payload: string;
  sig: string;
}

export interface Projections {
  learners: Record<string, LearnerProfile>;
  course_progress: Record<string, CourseProgressSummary>;
  quiz_results: Record<string, QuizResultSummary>;
  attendance: Record<string, AttendanceRecord>;
  certificates: Record<string, CertificateRecord>;
  total_events: number;
}
