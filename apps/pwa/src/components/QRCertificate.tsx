import React, { useState } from 'react';
import { ShieldCheck, Award, CheckCircle2, Copy, Download } from 'lucide-react';

interface QRCertificateProps {
  learnerName: string;
  courseTitle: string;
  issuedAt: string;
  qrPayload: string;
  ncctPubKey: string;
}

export const QRCertificate: React.FC<QRCertificateProps> = ({
  learnerName,
  courseTitle,
  issuedAt,
  qrPayload,
  ncctPubKey
}) => {
  const [copied, setCopied] = useState(false);

  const handleCopyPayload = () => {
    navigator.clipboard.writeText(qrPayload);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  return (
    <div className="card" style={{
      border: '2px solid var(--primary-color)',
      borderRadius: '16px',
      padding: '2rem',
      backgroundColor: '#FFFFFF',
      boxShadow: 'var(--shadow-md)',
      position: 'relative',
      maxWidth: '640px',
      margin: '0 auto 1.5rem auto'
    }}>
      {/* Header Emblem */}
      <div style={{ textAlign: 'center', marginBottom: '1.5rem' }}>
        <div style={{
          display: 'inline-flex',
          padding: '0.75rem',
          borderRadius: '50%',
          backgroundColor: 'var(--primary-light)',
          color: 'var(--primary-color)',
          marginBottom: '0.5rem'
        }}>
          <Award size={36} />
        </div>
        <h3 style={{ fontSize: '1.25rem', fontWeight: 800, color: 'var(--primary-color)', letterSpacing: '0.5px' }}>
          NATIONAL COUNCIL FOR COOPERATIVE TRAINING
        </h3>
        <p style={{ fontSize: '0.875rem', color: 'var(--text-muted)', fontWeight: 600 }}>
          Ministry of Cooperation, Government of India
        </p>
      </div>

      {/* Certificate Main Text */}
      <div style={{ textAlign: 'center', marginBottom: '1.5rem', borderTop: '1px solid var(--border-color)', borderBottom: '1px solid var(--border-color)', padding: '1.5rem 0' }}>
        <p style={{ fontSize: '0.875rem', color: 'var(--text-muted)', textTransform: 'uppercase' }}>
          THIS IS TO CERTIFY THAT
        </p>
        <h2 style={{ fontSize: '1.5rem', fontWeight: 800, color: 'var(--text-main)', margin: '0.5rem 0' }}>
          {learnerName}
        </h2>
        <p style={{ fontSize: '0.875rem', color: 'var(--text-muted)' }}>
          has successfully completed the offline training module & assessment in
        </p>
        <h3 style={{ fontSize: '1.125rem', fontWeight: 700, color: 'var(--primary-color)', marginTop: '0.5rem' }}>
          {courseTitle}
        </h3>
      </div>

      {/* QR & Verification Badge Row */}
      <div style={{
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'space-between',
        flexWrap: 'wrap',
        gap: '1rem',
        backgroundColor: 'var(--bg-color)',
        padding: '1rem',
        borderRadius: '12px',
        border: '1px dashed var(--border-color)'
      }}>
        {/* Mock/Generated QR Code visualizer */}
        <div style={{ textAlign: 'center' }}>
          <div style={{
            width: '120px',
            height: '120px',
            backgroundColor: '#FFF',
            border: '2px solid var(--text-main)',
            borderRadius: '8px',
            padding: '8px',
            display: 'grid',
            gridTemplateColumns: 'repeat(6, 1fr)',
            gap: '2px',
            margin: '0 auto 0.25rem auto'
          }}>
            {Array.from({ length: 36 }).map((_, i) => (
              <div
                key={i}
                style={{
                  backgroundColor: (i % 2 === 0 || i % 5 === 0) ? '#0F172A' : '#FFFFFF',
                  borderRadius: '1px'
                }}
              />
            ))}
          </div>
          <span style={{ fontSize: '0.75rem', fontWeight: 700, color: 'var(--text-muted)' }}>
            Ed25519 Signed QR
          </span>
        </div>

        {/* Verification Metadata */}
        <div style={{ flex: 1, minWidth: '220px' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.35rem', marginBottom: '0.5rem' }}>
            <CheckCircle2 size={18} color="var(--success-color)" />
            <strong style={{ fontSize: '0.875rem', color: 'var(--success-color)' }}>
              100% Offline Verifiable
            </strong>
          </div>
          <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)', display: 'flex', flexDirection: 'column', gap: '0.25rem' }}>
            <div>Issued At HLC: <code>{issuedAt.slice(0, 20)}...</code></div>
            <div>Issuer Authority: <code>NCCT_GOI_01</code></div>
            <div>Public Key: <code>{ncctPubKey.slice(0, 16)}...</code></div>
          </div>
          <button
            className="btn-secondary"
            onClick={handleCopyPayload}
            style={{ marginTop: '0.75rem', height: '32px', minHeight: '32px', padding: '0 0.5rem', fontSize: '0.75rem', width: '100%' }}
          >
            <Copy size={12} style={{ marginRight: '4px' }} /> {copied ? 'Payload Copied!' : 'Copy Compact Payload'}
          </button>
        </div>
      </div>

      <div style={{ marginTop: '1rem', textAlign: 'center', fontSize: '0.75rem', color: 'var(--text-muted)' }}>
        Note: Offline verification confirms authenticity via Ed25519 signature but cannot check real-time revocation without connection.
      </div>
    </div>
  );
};
