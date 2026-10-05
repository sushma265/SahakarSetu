import React, { useState, useEffect } from 'react';
import { Building2, QrCode, Users, AlertTriangle, CheckCircle2, Clock } from 'lucide-react';
import { localEngine } from '../services/localEngine';
import { Projections } from '@protocol/events';
import { EdgeHubStatus } from '../components/EdgeHubStatus';

export const InstitutionSession: React.FC = () => {
  const [projections, setProjections] = useState<Projections | null>(null);
  const [sessionName, setSessionName] = useState('Morning PACS Accounting Session');
  const [sessionId, setSessionId] = useState('session_morning');
  const [programmeId, setProgrammeId] = useState('prog_ncct_01');
  const [qrToken, setQrToken] = useState('HMAC_INIT_TOKEN');
  const [expiresIn, setExpiresIn] = useState(30);

  useEffect(() => {
    loadData();
    const timer = setInterval(() => {
      // Refresh rotating QR HMAC token window (30s window)
      const nowSec = Math.floor(Date.now() / 1000);
      const windowIdx = Math.floor(nowSec / 30);
      const rem = 30 - (nowSec % 30);
      setExpiresIn(rem);
      setQrToken(`HMAC_${sessionId}_${windowIdx.toString(16)}`);
    }, 1000);

    return () => clearInterval(timer);
  }, [sessionId]);

  const loadData = async () => {
    const proj = await localEngine.getProjections();
    setProjections(proj);
  };

  const attendanceList = projections?.attendance ? Object.values(projections.attendance) : [];

  return (
    <div style={{ maxWidth: '1000px', margin: '1.5rem auto', padding: '0 1rem' }}>
      {/* Session Management Header */}
      <div className="card">
        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', flexWrap: 'wrap', gap: '1rem' }}>
          <div>
            <span className="badge badge-info">RICM Chandigarh - Centre Hub</span>
            <h2 style={{ fontSize: '1.5rem', fontWeight: 800, marginTop: '0.25rem' }}>
              Programme Session Hub & Live Roster
            </h2>
            <p style={{ fontSize: '0.875rem', color: 'var(--text-muted)' }}>
              Programme ID: <code>{programmeId}</code> | Session: <code>{sessionId}</code>
            </p>
          </div>

          <div style={{ display: 'flex', gap: '0.5rem' }}>
            <button className="btn-secondary" onClick={() => setSessionId('session_afternoon')}>
              Switch to Afternoon Session
            </button>
          </div>
        </div>
      </div>

      <EdgeHubStatus />

      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1rem', flexWrap: 'wrap' }}>
        {/* Rotating QR Screen */}
        <div className="card" style={{ textAlign: 'center', border: '2px solid var(--primary-color)' }}>
          <h3 style={{ fontSize: '1.125rem', fontWeight: 700, marginBottom: '0.5rem' }}>
            Live Display Rotating Session QR (Demo Visualization)
          </h3>
          <p style={{ fontSize: '0.875rem', color: 'var(--text-muted)', marginBottom: '1rem' }}>
            Trainees scan this screen using PWA camera to record signed attendance event.
          </p>

          <div style={{
            width: '180px', height: '180px', backgroundColor: '#FFF',
            border: '3px solid var(--primary-color)', borderRadius: '12px',
            margin: '0 auto 1rem auto', padding: '12px',
            display: 'grid', gridTemplateColumns: 'repeat(8, 1fr)', gap: '2px'
          }}>
            {Array.from({ length: 64 }).map((_, i) => (
              <div
                key={i}
                style={{
                  backgroundColor: (i % 3 === 0 || i % 7 === 0) ? '#0F766E' : '#FFFFFF',
                  borderRadius: '1px'
                }}
              />
            ))}
          </div>

          <div style={{ display: 'inline-flex', alignItems: 'center', gap: '0.35rem' }} className="badge badge-warning">
            <Clock size={14} /> Token Rotates in: <strong>{expiresIn}s</strong>
          </div>

          <div style={{ marginTop: '0.75rem', fontSize: '0.75rem', color: 'var(--text-muted)' }}>
            Rotating Token: <code>{qrToken}</code>
          </div>
        </div>

        {/* Live Attendance Roster */}
        <div className="card">
          <h3 style={{ fontSize: '1.125rem', fontWeight: 700, marginBottom: '0.5rem' }}>
            Live Attendance Log ({attendanceList.length} Trainees Present)
          </h3>
          <p style={{ fontSize: '0.875rem', color: 'var(--text-muted)', marginBottom: '1rem' }}>
            Collapsed to earliest HLC. Conflicting device claims are flagged automatically.
          </p>

          {attendanceList.length === 0 ? (
            <div style={{ textAlign: 'center', padding: '2rem', color: 'var(--text-muted)' }}>
              No attendance marks recorded yet for this session.
            </div>
          ) : (
            <div style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem', maxHeight: '280px', overflowY: 'auto' }}>
              {attendanceList.map((att, idx) => (
                <div key={idx} style={{
                  padding: '0.75rem', borderRadius: '8px', border: '1px solid var(--border-color)',
                  backgroundColor: att.has_conflict ? 'var(--accent-light)' : 'var(--surface-color)',
                  display: 'flex', alignItems: 'center', justifyContent: 'space-between'
                }}>
                  <div>
                    <strong style={{ fontSize: '0.875rem' }}>Learner: {att.learner_id}</strong>
                    <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>
                      Earliest HLC: <code>{att.marked_at_hlc?.slice(0, 18)}</code>
                    </div>
                  </div>

                  {att.has_conflict ? (
                    <span className="badge badge-warning" title={`Conflict between devices: ${att.conflicting_devices?.join(', ')}`}>
                      <AlertTriangle size={12} style={{ marginRight: '4px' }} /> Conflict Flagged
                    </span>
                  ) : (
                    <span className="badge badge-success">
                      <CheckCircle2 size={12} style={{ marginRight: '4px' }} /> Verified
                    </span>
                  )}
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  );
};
