import React from 'react';
import { Calendar, Home, Camera, Clock, MapPin } from 'lucide-react';
import { RoadmapBadge } from '../components/RoadmapBadge';

export const RoadmapPages: React.FC<{ type: 'timetable' | 'hostel' | 'face' }> = ({ type }) => {
  if (type === 'timetable') {
    return (
      <div style={{ maxWidth: '800px', margin: '1.5rem auto', padding: '0 1rem' }}>
        <div className="card">
          <RoadmapBadge featureName="Interactive Timetable & Calendar" />
          <h2 style={{ fontSize: '1.5rem', fontWeight: 800, margin: '0.5rem 0' }}>
            RICM Training Session Timetable
          </h2>
          <p style={{ fontSize: '0.875rem', color: 'var(--text-muted)', marginBottom: '1.5rem' }}>
            Static preview of daily schedule for VAMNICOM, RICMs, and ICMs training programmes.
          </p>

          <div style={{ display: 'flex', flexDirection: 'column', gap: '0.75rem' }}>
            <div style={{ padding: '0.75rem', borderRadius: '8px', border: '1px solid var(--border-color)', display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
              <div>
                <strong>09:30 AM - 11:30 AM: PACS Digital Accounting & UPI Cashbook</strong>
                <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>Hall A, RICM Chandigarh | Faculty: Dr. S. Verma</div>
              </div>
              <span className="badge badge-info">Morning Session</span>
            </div>

            <div style={{ padding: '0.75rem', borderRadius: '8px', border: '1px solid var(--border-color)', display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
              <div>
                <strong>02:00 PM - 04:00 PM: Cooperative Laws & Governance Framework</strong>
                <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>Hall B, RICM Chandigarh | Faculty: Prof. A. Sharma</div>
              </div>
              <span className="badge badge-warning">Afternoon Session</span>
            </div>
          </div>
        </div>
      </div>
    );
  }

  if (type === 'hostel') {
    return (
      <div style={{ maxWidth: '800px', margin: '1.5rem auto', padding: '0 1rem' }}>
        <div className="card">
          <RoadmapBadge featureName="Hostel & Logistics Booking" />
          <h2 style={{ fontSize: '1.5rem', fontWeight: 800, margin: '0.5rem 0' }}>
            Trainee Hostel & Logistics Management
          </h2>
          <p style={{ fontSize: '0.875rem', color: 'var(--text-muted)', marginBottom: '1.5rem' }}>
            Static preview of hostel room allocations, mess timings, and transit logistics for residential training batches.
          </p>

          <div className="card" style={{ backgroundColor: 'var(--bg-color)' }}>
            <h3 style={{ fontSize: '1.125rem', fontWeight: 700, marginBottom: '0.5rem' }}>Assigned Accommodations</h3>
            <p style={{ fontSize: '0.875rem' }}>Hostel Block 2, Room 204 (Twin Sharing)</p>
            <p style={{ fontSize: '0.875rem', color: 'var(--text-muted)' }}>Mess Timings: Breakfast 08:00 AM | Dinner 08:00 PM</p>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div style={{ maxWidth: '800px', margin: '1.5rem auto', padding: '0 1rem' }}>
      <div className="card">
        <RoadmapBadge featureName="On-Device Face Recognition Hardware Integration" />
        <h2 style={{ fontSize: '1.5rem', fontWeight: 800, margin: '0.5rem 0' }}>
          Face Recognition Attendance Verification (Future Hardware Integration)
        </h2>
        <p style={{ fontSize: '0.875rem', color: 'var(--text-muted)', marginBottom: '1.5rem' }}>
          Static mock preview for dedicated camera kiosk integration at hub centers.
        </p>

        <div style={{
          backgroundColor: '#0F172A', color: '#FFF', padding: '3rem 1rem', borderRadius: '12px',
          textAlign: 'center', marginBottom: '1rem'
        }}>
          <Camera size={48} color="#0F766E" style={{ marginBottom: '1rem' }} />
          <h3>Face Recognition Hardware Mode</h3>
          <p style={{ fontSize: '0.875rem', color: '#94A3B8' }}>
            [Future Hardware Integration - Non-Goal for Software-Only Core Protocol Demo]
          </p>
        </div>
      </div>
    </div>
  );
};
