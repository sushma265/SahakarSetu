import React, { useState } from 'react';
import { ShieldCheck, ShieldAlert, CheckCircle2, AlertTriangle, FileCheck, RefreshCw } from 'lucide-react';
import { verifyEventHex as verifyEvent } from '@protocol/crypto';

export const OfflineVerifyPage: React.FC = () => {
  const [payloadInput, setPayloadInput] = useState('');
  const [verificationResult, setVerificationResult] = useState<{
    status: 'VERIFIED' | 'TAMPERED' | 'INVALID_FORMAT' | null;
    decodedData?: any;
    errorMsg?: string;
  }>({ status: null });

  // Fixed NCCT Public Key embedded in PWA for offline verification
  const embeddedNcctPubKey = '96d067a19125c8b9d6a9d169da3197c25247159330ffc9d8466c7387939ffd4c';

  const base64urlDecode = (str: string): string => {
    let base64 = str.replace(/-/g, '+').replace(/_/g, '/');
    while (base64.length % 4) {
      base64 += '=';
    }
    return atob(base64);
  };

  const handleVerify = async () => {
    if (!payloadInput.trim()) return;

    try {
      let rawJson: string;
      if (payloadInput.trim().startsWith('{')) {
        rawJson = payloadInput.trim();
      } else {
        rawJson = base64urlDecode(payloadInput.trim());
      }

      const parsed = JSON.parse(rawJson);
      if (!parsed.sig) {
        setVerificationResult({
          status: 'TAMPERED',
          decodedData: parsed,
          errorMsg: 'Missing Ed25519 cryptographic signature in payload.'
        });
        return;
      }

      // Verify Ed25519 signature using embedded public key
      const isValid = await verifyEvent(parsed, embeddedNcctPubKey);

      if (isValid) {
        setVerificationResult({
          status: 'VERIFIED',
          decodedData: parsed
        });
      } else {
        setVerificationResult({
          status: 'TAMPERED',
          decodedData: parsed,
          errorMsg: 'SIGNATURE VERIFICATION FAILED! The certificate payload has been tampered with or modified.'
        });
      }
    } catch (err: any) {
      setVerificationResult({
        status: 'INVALID_FORMAT',
        errorMsg: 'Could not parse payload: ' + err.message
      });
    }
  };

  const handleLoadSampleValid = () => {
    // Generate valid sample payload json
    const sample = JSON.stringify({
      v: 1,
      learner_id: 'learner_1',
      course_id: 'course_dfl',
      issued_at: '2026-10-01T10:00:00.000Z',
      issuer_id: 'NCCT_GOI_01',
      sig: '4cf20f7c2943dfa824e119f20e385955d5908d7dbcb392178af3dc01800d1674e8a06199529ca74a0024a876dabe0912757fefadc96326866bb18fcc8af56e04'
    });
    setPayloadInput(sample);
  };

  const handleLoadSampleTampered = () => {
    const sample = JSON.stringify({
      v: 1,
      learner_id: 'learner_1_TAMPERED',
      course_id: 'course_dfl',
      issued_at: '2026-10-01T10:00:00.000Z',
      issuer_id: 'NCCT_GOI_01',
      sig: '0000ffff0000ffff0000ffff0000ffff0000ffff0000ffff0000ffff0000ffff'
    });
    setPayloadInput(sample);
  };

  return (
    <div style={{ maxWidth: '800px', margin: '1.5rem auto', padding: '0 1rem' }}>
      <div className="card">
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem', marginBottom: '0.5rem' }}>
          <FileCheck size={32} color="var(--primary-color)" />
          <div>
            <h2 style={{ fontSize: '1.5rem', fontWeight: 800 }}>
              Offline Certificate Verification (/verify)
            </h2>
            <span className="badge badge-success">Works 100% Offline with Zero Connectivity</span>
          </div>
        </div>
        <p style={{ fontSize: '0.875rem', color: 'var(--text-muted)', marginBottom: '1rem' }}>
          Paste the base64url QR payload or raw certificate payload to verify its cryptographic Ed25519 signature against the embedded NCCT public key.
        </p>

        {/* Input Text Area */}
        <div style={{ marginBottom: '1rem' }}>
          <textarea
            value={payloadInput}
            onChange={e => setPayloadInput(e.target.value)}
            rows={5}
            placeholder="Paste compact base64url QR code payload or JSON payload here..."
            style={{ width: '100%', padding: '0.75rem', borderRadius: '8px', border: '1px solid var(--border-color)', fontFamily: 'monospace', fontSize: '0.875rem' }}
          />
        </div>

        <div style={{ display: 'flex', gap: '0.5rem', flexWrap: 'wrap', marginBottom: '1rem' }}>
          <button className="btn-primary" onClick={handleVerify}>
            <ShieldCheck size={16} style={{ marginRight: '6px' }} /> Verify Signature Offline
          </button>
          <button className="btn-secondary" onClick={handleLoadSampleValid}>
            Load Valid Sample
          </button>
          <button className="btn-danger" onClick={handleLoadSampleTampered}>
            Load Tampered Sample
          </button>
        </div>

        {/* Disclaimer Warning */}
        <div style={{ padding: '0.75rem', borderRadius: '8px', backgroundColor: 'var(--bg-color)', fontSize: '0.75rem', color: 'var(--text-muted)' }}>
          <strong>Important Security Note:</strong> Offline verification confirms authenticity via Ed25519 public key signature but cannot check real-time revocation without an active network connection.
        </div>
      </div>

      {/* Verification Result Display Card */}
      {verificationResult.status === 'VERIFIED' && (
        <div className="card" style={{ border: '2px solid var(--success-color)', backgroundColor: 'var(--success-light)' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem', color: 'var(--success-color)', marginBottom: '0.75rem' }}>
            <CheckCircle2 size={32} />
            <h3 style={{ fontSize: '1.25rem', fontWeight: 800 }}>
              AUTHENTIC CERTIFICATE VERIFIED (Ed25519 OK)
            </h3>
          </div>
          <p style={{ fontSize: '0.875rem', marginBottom: '0.75rem', color: 'var(--text-main)' }}>
            The signature over this credential matches the official NCCT Public Key. No tampering detected.
          </p>

          <pre style={{ backgroundColor: '#FFF', padding: '0.75rem', borderRadius: '6px', fontSize: '0.75rem', overflowX: 'auto', border: '1px solid var(--border-color)' }}>
            {JSON.stringify(verificationResult.decodedData, null, 2)}
          </pre>
        </div>
      )}

      {verificationResult.status === 'TAMPERED' && (
        <div className="card" style={{ border: '2px solid var(--danger-color)', backgroundColor: 'var(--danger-light)' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem', color: 'var(--danger-color)', marginBottom: '0.75rem' }}>
            <ShieldAlert size={32} />
            <h3 style={{ fontSize: '1.25rem', fontWeight: 800 }}>
              INVALID / TAMPERED CERTIFICATE DETECTED!
            </h3>
          </div>
          <p style={{ fontSize: '0.875rem', color: 'var(--danger-color)', fontWeight: 700, marginBottom: '0.75rem' }}>
            {verificationResult.errorMsg}
          </p>

          <pre style={{ backgroundColor: '#FFF', padding: '0.75rem', borderRadius: '6px', fontSize: '0.75rem', overflowX: 'auto', border: '1px solid var(--border-color)' }}>
            {JSON.stringify(verificationResult.decodedData, null, 2)}
          </pre>
        </div>
      )}

      {verificationResult.status === 'INVALID_FORMAT' && (
        <div className="card" style={{ border: '2px solid var(--accent-color)', backgroundColor: 'var(--accent-light)' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem', color: 'var(--accent-color)' }}>
            <AlertTriangle size={28} />
            <div>
              <h4 style={{ fontWeight: 700 }}>Invalid Payload Format</h4>
              <p style={{ fontSize: '0.875rem' }}>{verificationResult.errorMsg}</p>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
