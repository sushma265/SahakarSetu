import { db, LocalEventRecord } from '../db/database';
import { localEngine } from './localEngine';
import { Event } from '@protocol/events';

export interface SyncStatus {
  isOnline: boolean;
  hubUrl: string;
  cloudUrl: string;
  pendingCount: number;
  lastSyncTime: string | null;
  conflictsResolvedCount: number;
  syncing: boolean;
  error: string | null;
}

class SyncService {
  private static instance: SyncService;
  private hubUrl = (import.meta.env.VITE_HUB_URL || 'http://localhost:8000');
  private cloudUrl = (import.meta.env.VITE_CLOUD_URL || 'http://localhost:8001');
  private isOnlineMode = true;

  private listeners: Array<(status: SyncStatus) => void> = [];
  private lastSyncTime: string | null = null;
  private conflictsResolvedCount = 0;
  private isSyncing = false;
  private lastError: string | null = null;

  private constructor() {
    window.addEventListener('online', () => this.notifyListeners());
    window.addEventListener('offline', () => this.notifyListeners());
  }

  static getInstance(): SyncService {
    if (!SyncService.instance) {
      SyncService.instance = new SyncService();
    }
    return SyncService.instance;
  }

  setOnlineMode(online: boolean) {
    this.isOnlineMode = online;
    this.notifyListeners();
    if (online) {
      this.triggerSync();
    }
  }

  getOnlineMode(): boolean {
    return this.isOnlineMode && navigator.onLine;
  }

  subscribe(listener: (status: SyncStatus) => void): () => void {
    this.listeners.push(listener);
    this.getStatus().then(status => listener(status));
    return () => {
      this.listeners = this.listeners.filter(l => l !== listener);
    };
  }

  async getStatus(): Promise<SyncStatus> {
    const unsynced = await localEngine.getUnsyncedEvents();
    return {
      isOnline: this.getOnlineMode(),
      hubUrl: this.hubUrl,
      cloudUrl: this.cloudUrl,
      pendingCount: unsynced.length,
      lastSyncTime: this.lastSyncTime,
      conflictsResolvedCount: this.conflictsResolvedCount,
      syncing: this.isSyncing,
      error: this.lastError
    };
  }

  private async notifyListeners() {
    const status = await this.getStatus();
    this.listeners.forEach(l => l(status));
  }

  async triggerSync(): Promise<{ success: boolean; pushed: number; pulled: number }> {
    if (!this.getOnlineMode()) {
      return { success: false, pushed: 0, pulled: 0 };
    }

    this.isSyncing = true;
    this.lastError = null;
    await this.notifyListeners();

    try {
      const unsynced = await localEngine.getUnsyncedEvents();
      let pushedCount = 0;
      let pulledCount = 0;

      if (unsynced.length > 0) {
        // Try push to Hub first, fallback to Cloud
        const eventsToSend = unsynced.map(e => {
          const { synced, received_at, ...rest } = e;
          return rest;
        });

        let resp = await fetch(`${this.hubUrl}/sync/push`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            events: eventsToSend,
            device_id: localEngine.getDeviceId()
          })
        }).catch(() => null);

        if (!resp || !resp.ok) {
          // Fallback to cloud
          resp = await fetch(`${this.cloudUrl}/sync/push`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
              events: eventsToSend,
              device_id: localEngine.getDeviceId()
            })
          }).catch(() => null);
        }

        if (resp && resp.ok) {
          const data = await resp.json();
          pushedCount = data.added || 0;
          await localEngine.markEventsSynced(unsynced.map(e => e.id));
        }
      }

      // Pull latest events from Hub / Cloud
      let pullResp = await fetch(`${this.hubUrl}/sync/pull`).catch(() => null);
      if (!pullResp || !pullResp.ok) {
        pullResp = await fetch(`${this.cloudUrl}/sync/pull`).catch(() => null);
      }

      if (pullResp && pullResp.ok) {
        const data = await pullResp.json();
        const pulledEvents: Event[] = data.events || [];
        pulledCount = pulledEvents.length;

        for (const ev of pulledEvents) {
          const existing = await db.events.get(ev.id);
          if (!existing) {
            await db.events.put({
              ...ev,
              synced: 1,
              received_at: Date.now()
            });
          }
        }
      }

      // Check conflicts count
      const proj = await localEngine.getProjections();
      let conflicts = 0;
      Object.values(proj.attendance).forEach(att => {
        if (att.has_conflict) conflicts++;
      });
      this.conflictsResolvedCount = conflicts;

      this.lastSyncTime = new Date().toLocaleTimeString();
      this.isSyncing = false;
      await this.notifyListeners();
      return { success: true, pushed: pushedCount, pulled: pulledCount };
    } catch (err: any) {
      this.lastError = err.message || 'Sync failed';
      this.isSyncing = false;
      await this.notifyListeners();
      return { success: false, pushed: 0, pulled: 0 };
    }
  }

  async exportBundleJSON(): Promise<string> {
    const events = await db.events.toArray();
    const cleanEvents = events.map(e => {
      const { synced, received_at, ...rest } = e;
      return rest;
    });

    const bundle = {
      bundle_id: 'bundle_' + Date.now(),
      exported_at: new Date().toISOString(),
      exporter_device: localEngine.getDeviceId(),
      event_count: cleanEvents.length,
      events: cleanEvents
    };

    return JSON.stringify(bundle, null, 2);
  }

  async importBundleJSON(jsonString: string): Promise<{ added: number; total: number }> {
    try {
      const bundle = JSON.parse(jsonString);
      const events: Event[] = bundle.events || [];
      let added = 0;

      for (const ev of events) {
        const existing = await db.events.get(ev.id);
        if (!existing) {
          await db.events.put({
            ...ev,
            synced: 0,
            received_at: Date.now()
          });
          added++;
        }
      }

      await this.notifyListeners();
      return { added, total: events.length };
    } catch (err: any) {
      throw new Error('Invalid event bundle JSON format: ' + err.message);
    }
  }
}

export const syncService = SyncService.getInstance();
