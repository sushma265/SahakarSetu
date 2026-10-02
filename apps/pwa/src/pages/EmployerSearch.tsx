import React, { useState, useEffect } from 'react';
import { Briefcase, Search, ShieldCheck, Award, UserCheck } from 'lucide-react';

export const EmployerSearch: React.FC = () => {
  const [searchTerm, setSearchTerm] = useState('');
  const [candidates, setCandidates] = useState<any[]>([]);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    fetchCandidates();
  }, []);

  const fetchCandidates = async () => {
    setLoading(true);
    try {
      const resp = await fetch(`${import.meta.env.VITE_CLOUD_URL || 'http://localhost:8001'}/api/employer/search?skill=${encodeURIComponent(searchTerm)}`);
      if (resp.ok) {
        const data = await resp.json();
        setCandidates(data.candidates || []);
      } else {
        // Fallback demo candidates
        setCandidates(getDemoCandidates());
      }
    } catch (e) {
      setCandidates(getDemoCandidates());
    } finally {
      setLoading(false);
    }
  };

  const getDemoCandidates = () => [
    {
      learner_id: 'learner_1',
      name: 'Ramesh Kumar',
      institution_id: 'RICM Chandigarh',
      skills: ['Digital Financial Literacy', 'PACS Accounting', 'UPI Ledger Management'],
      certificates_count: 1,
      certificates: [{ certificate_id: 'cert_dfl_01', course_id: 'course_dfl' }]
    },
    {
      learner_id: 'learner_2',
      name: 'Priya Sharma',
      institution_id: 'RICM Patna',
      skills: ['Cooperative Governance', 'SHG Credit Management'],
      certificates_count: 1,
      certificates: [{ certificate_id: 'cert_gov_02', course_id: 'course_gov' }]
    }
  ];

  return (
    <div style={{ maxWidth: '1000px', margin: '1.5rem auto', padding: '0 1rem' }}>
      <div className="card">
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem', marginBottom: '0.5rem' }}>
          <Briefcase size={28} color="var(--primary-color)" />
          <h2 style={{ fontSize: '1.5rem', fontWeight: 800 }}>
            Cooperative Employer Skill & Verification Portal
          </h2>
        </div>
        <p style={{ fontSize: '0.875rem', color: 'var(--text-muted)', marginBottom: '1rem' }}>
          Search candidate skill passports verified by NCCT Ed25519 cryptographic event logs. Only candidates who have explicitly toggled consent are visible.
        </p>

        {/* Search Bar */}
        <div style={{ display: 'flex', gap: '0.5rem', marginBottom: '1rem' }}>
          <input
            type="text"
            placeholder="Search by skill (e.g. Digital Financial Literacy, PACS Accounting...)"
            value={searchTerm}
            onChange={e => setSearchTerm(e.target.value)}
            style={{ flex: 1, padding: '0.75rem', borderRadius: '8px', border: '1px solid var(--border-color)' }}
          />
          <button className="btn-primary" onClick={fetchCandidates}>
            <Search size={16} style={{ marginRight: '6px' }} /> Search Candidates
          </button>
        </div>
      </div>

      {/* Candidate List */}
      <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
        {candidates.map((c, i) => (
          <div key={i} className="card" style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '1rem' }}>
            <div>
              <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', marginBottom: '0.25rem' }}>
                <h3 style={{ fontSize: '1.125rem', fontWeight: 700 }}>{c.name}</h3>
                <span className="badge badge-success">
                  <ShieldCheck size={12} style={{ marginRight: '3px' }} /> Consent Verified
                </span>
              </div>
              <p style={{ fontSize: '0.875rem', color: 'var(--text-muted)', marginBottom: '0.5rem' }}>
                Institution: <strong>{c.institution_id}</strong> | ID: <code>{c.learner_id}</code>
              </p>

              <div style={{ display: 'flex', gap: '0.35rem', flexWrap: 'wrap' }}>
                {c.skills.map((s: string, sIdx: number) => (
                  <span key={sIdx} className="badge badge-info">{s}</span>
                ))}
              </div>
            </div>

            <div>
              <span className="badge badge-success" style={{ padding: '0.5rem 0.75rem', fontSize: '0.875rem' }}>
                <Award size={16} style={{ marginRight: '4px' }} /> {c.certificates_count} NCCT Signed Credentials
              </span>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};
