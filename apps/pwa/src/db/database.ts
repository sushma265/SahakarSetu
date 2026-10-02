import Dexie, { Table } from 'dexie';
import { Event } from '@protocol/events';

export interface LocalEventRecord extends Event {
  synced: number; // 0 = false, 1 = true
  received_at?: number;
}

export interface LearnerRecord {
  learner_id: string;
  name: string;
  phone: string;
  institution_id: string;
  public_key: string;
  private_key_hex: string;
  created_at: number;
}

export interface CourseRecord {
  course_id: string;
  title_en: string;
  title_hi: string;
  description_en: string;
  description_hi: string;
  lessons: Array<{
    lesson_id: string;
    title_en: string;
    title_hi: string;
    content_type: 'video' | 'pdf' | 'text';
    content_en: string;
    content_hi: string;
  }>;
  quiz: {
    quiz_id: string;
    title: string;
    questions: Array<{
      id: string;
      question_en: string;
      question_hi: string;
      options_en: string[];
      options_hi: string[];
      correct_index: number;
    }>;
  };
}

export interface AppSetting {
  key: string;
  value: any;
}

export class SahakarSetuDB extends Dexie {
  events!: Table<LocalEventRecord>;
  learners!: Table<LearnerRecord>;
  courses!: Table<CourseRecord>;
  settings!: Table<AppSetting>;

  constructor() {
    super('SahakarSetuDatabase');
    this.version(1).stores({
      events: 'id, learner_id, programme_id, type, hlc, synced',
      learners: 'learner_id, institution_id',
      courses: 'course_id',
      settings: 'key'
    });
  }
}

export const db = new SahakarSetuDB();
