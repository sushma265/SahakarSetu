import { db, LocalEventRecord } from '../db/database';
import { EventLogTS } from '@protocol/merge';
import { HLC } from '@protocol/hlc';
import { Event, EventType, Projections } from '@protocol/events';
import { generateUUIDv7, signEventHex as signEvent, generateKeyPair } from '@protocol/crypto';

export class LocalEngine {
  private static instance: LocalEngine;
  private deviceId: string;
  private currentHlc?: HLC;

  private constructor() {
    let devId = localStorage.getItem('sahakarsetu_device_id');
    if (!devId) {
      devId = 'dev_pwa_' + Math.random().toString(36).substring(2, 9);
      localStorage.setItem('sahakarsetu_device_id', devId);
    }
    this.deviceId = devId;
  }

  static getInstance(): LocalEngine {
    if (!LocalEngine.instance) {
      LocalEngine.instance = new LocalEngine();
    }
    return LocalEngine.instance;
  }

  getDeviceId(): string {
    return this.deviceId;
  }

  getNextHLC(): string {
    this.currentHlc = HLC.now(this.deviceId, this.currentHlc);
    return this.currentHlc.toStr();
  }

  async createAndIngestEvent(
    learnerId: string,
    programmeId: string,
    type: EventType,
    payload: Record<string, any>,
    privateKeyHex?: string
  ): Promise<LocalEventRecord> {
    const hlcStr = this.getNextHLC();
    const eventId = generateUUIDv7();

    const rawEvent: Event = {
      id: eventId,
      device_id: this.deviceId,
      learner_id: learnerId,
      programme_id: programmeId,
      type: type,
      payload: payload,
      hlc: hlcStr,
      sig: ''
    };

    if (privateKeyHex) {
      rawEvent.sig = await signEvent(rawEvent, privateKeyHex);
    } else {
      // Fallback key lookup or generate
      const learner = await db.learners.get(learnerId);
      if (learner && learner.private_key_hex) {
        rawEvent.sig = await signEvent(rawEvent, learner.private_key_hex);
      } else {
        // Mock sign for offline demo
        rawEvent.sig = 'mock_sig_' + Math.random().toString(36).substring(2);
      }
    }

    const localRecord: LocalEventRecord = {
      ...rawEvent,
      synced: 0,
      received_at: Date.now()
    };

    await db.events.put(localRecord);
    return localRecord;
  }

  async getProjections(): Promise<Projections> {
    const events = await db.events.toArray();
    const learners = await db.learners.toArray();

    const pubKeyMap: Record<string, string> = {};
    learners.forEach(l => {
      if (l.public_key) pubKeyMap[l.learner_id] = l.public_key;
    });

    const logEngine = new EventLogTS(pubKeyMap);
    events.forEach(e => {
      logEngine.eventsById.set(e.id, e);
    });

    return logEngine.computeProjections();
  }

  async getUnsyncedEvents(): Promise<LocalEventRecord[]> {
    return await db.events.where('synced').equals(0).toArray();
  }

  async markEventsSynced(ids: string[]) {
    await db.events.where('id').anyOf(ids).modify({ synced: 1 });
  }
}

export const localEngine = LocalEngine.getInstance();
