import React, { useState } from 'react';
import { Cpu, Wifi, WifiOff, HardDrive, BatteryCharging, AlertTriangle, ShieldCheck } from 'lucide-react';

export const EdgeHubStatus: React.FC = () => {
  const [wanStatus, setWanStatus] = useState<boolean>(true);
  const [simulateResult, setSimulateResult] = useState<string>('');

  const simulateTap = async (uid: string, isOutOfWindow: boolean) => {
    try {
      const resp = await fetch('http://localhost:8000/api/hub/hardware/simulate/scan', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ card_uid: uid, is_out_of_window: isOutOfWindow })
      });
      const data = await resp.json();
      setSimulateResult(data.result || 'No response');
    } catch (e) {
      setSimulateResult('Error connecting to simulator');
    }
  };

  return (
    <div className="card" style={{ marginBottom: '1.5rem', borderLeft: '4px solid var(--primary-color)' }}>
      <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem', marginBottom: '1rem' }}>
        <Cpu size={24} color="var(--primary-color)" />
        <h3 style={{ fontSize: '1.25rem', fontWeight: 800 }}>Physical Edge Hub (Simulator)</h3>
      </div>
      
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))', gap: '1rem', marginBottom: '1rem' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
          <BatteryCharging size={18} color="var(--success-color)" />
          <span style={{ fontSize: '0.875rem' }}>Power: AC / Battery Backup OK</span>
        </div>
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
          <HardDrive size={18} color="var(--success-color)" />
          <span style={{ fontSize: '0.875rem' }}>Storage: SQLite WAL Syncing</span>
        </div>
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
          <ShieldCheck size={18} color="var(--success-color)" />
          <span style={{ fontSize: '0.875rem' }}>Reader: Online (USB HID)</span>
        </div>
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
          {wanStatus ? <Wifi size={18} color="var(--success-color)" /> : <WifiOff size={18} color="var(--danger-color)" />}
          <span style={{ fontSize: '0.875rem' }}>WAN: {wanStatus ? 'Connected (Sync Active)' : 'Disconnected (Offline Mode)'}</span>
        </div>
      </div>

      <div style={{ borderTop: '1px solid var(--border-color)', paddingTop: '1rem' }}>
        <h4 style={{ fontSize: '1rem', fontWeight: 700, marginBottom: '0.75rem' }}>Hardware Simulator Controls</h4>
        <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.5rem' }}>
          <button className="btn btn-outline" onClick={() => simulateTap('ramesh', false)}>
            Simulate Valid Card (Ramesh Kumar)
          </button>
          <button className="btn btn-outline" onClick={() => simulateTap('unknown_9217', false)}>
            Simulate Unknown Card (UID: 9217)
          </button>
          <button className="btn btn-outline" onClick={() => simulateTap('ramesh', true)}>
            Simulate Out-of-Window Attendance
          </button>
          <button className="btn btn-primary" onClick={() => setWanStatus(!wanStatus)}>
            Toggle WAN {wanStatus ? 'Disconnect' : 'Reconnect'}
          </button>
        </div>
        {simulateResult && (
          <div style={{ marginTop: '0.75rem', padding: '0.5rem', backgroundColor: 'var(--bg-color)', borderRadius: '4px', fontSize: '0.875rem' }}>
            <AlertTriangle size={14} style={{ display: 'inline', marginRight: '4px' }} />
            Simulator Result: {simulateResult}
          </div>
        )}
      </div>
    </div>
  );
};
