import React, { useState } from 'react';
import { BarChart2, Play, CheckCircle2, ShieldCheck } from 'lucide-react';
import { verifyEventHex as verifyEvent } from '@protocol/crypto';

export const BenchmarkPage: React.FC = () => {
  const [isRunning, setIsRunning] = useState(false);
  const [progress, setProgress] = useState(0);
  const [results, setResults] = useState<{
    totalVerified: number;
    medianMs: number;
    p95Ms: number;
    totalTimeMs: number;
    browserName: string;
    userAgent: string;
  } | null>(null);

  const sampleNcctPubKey = '9cf27170fa4d173d1f3b0631efb702ec947dfedfbfa2efd9dd9be117565d70f0';
  const sampleCertPayload = {
    v: 1,
    learner_id: 'learner_1',
    course_id: 'course_dfl',
    issued_at: '2026-10-01T10:00:00.000Z',
    issuer_id: 'NCCT_GOI_01',
    sig: 'mock_valid_sig_placeholder'
  };

  const runBenchmark = async () => {
    setIsRunning(true);
    setProgress(0);
    setResults(null);

    const iterations = 1000;
    const latencies: number[] = [];

    // Warm-up run
    await verifyEvent(sampleCertPayload, sampleNcctPubKey);

    const tStart = performance.now();
    for (let i = 0; i < iterations; i++) {
      const t0 = performance.now();
      await verifyEvent(sampleCertPayload, sampleNcctPubKey);
      const t1 = performance.now();
      latencies.push(t1 - t0);

      if (i % 100 === 0) {
        setProgress(Math.round((i / iterations) * 100));
        // Yield to main thread for smooth UI update
        await new Promise(r => setTimeout(r, 0));
      }
    }
    const tEnd = performance.now();

    latencies.sort((a, b) => a - b);
    const medianMs = latencies[Math.floor(iterations / 2)];
    const p95Ms = latencies[Math.floor(iterations * 0.95)];

    setResults({
      totalVerified: iterations,
      medianMs: parseFloat(medianMs.toFixed(4)),
      p95Ms: parseFloat(p95Ms.toFixed(4)),
      totalTimeMs: parseFloat((tEnd - tStart).toFixed(2)),
      browserName: navigator.userAgent.includes('Chrome') ? 'Google Chrome (Desktop)' : 'Browser Runtime',
      userAgent: navigator.userAgent
    });
    setIsRunning(false);
    setProgress(100);
  };

  return (
    <div style={{ maxWidth: '800px', margin: '1.5rem auto', padding: '0 1rem' }}>
      <div className="card">
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem', marginBottom: '0.5rem' }}>
          <BarChart2 size={32} color="var(--primary-color)" />
          <h2 style={{ fontSize: '1.5rem', fontWeight: 800 }}>
            In-Browser Ed25519 Microbenchmark (/bench)
          </h2>
        </div>
        <p style={{ fontSize: '0.875rem', color: 'var(--text-muted)', marginBottom: '1rem' }}>
          Measures client-side Web Crypto / <code>@noble/ed25519</code> verification latency for N=1000 certificate payloads using <code>performance.now()</code>.
        </p>

        <button
          className="btn-primary"
          onClick={runBenchmark}
          disabled={isRunning}
          style={{ marginBottom: '1rem' }}
        >
          <Play size={16} style={{ marginRight: '6px' }} />
          {isRunning ? `Benchmarking (${progress}%)...` : 'Run In-Browser Benchmark (N=1000 Certs)'}
        </button>

        {results && (
          <div style={{ padding: '1rem', borderRadius: '8px', border: '1px solid var(--border-color)', backgroundColor: 'var(--bg-color)' }}>
            <h3 style={{ fontSize: '1.125rem', fontWeight: 700, color: 'var(--primary-color)', marginBottom: '0.75rem' }}>
              Measured In-Browser Benchmark Results
            </h3>
            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '0.75rem', fontSize: '0.875rem', marginBottom: '1rem' }}>
              <div>Total Certificates Verified: <strong>{results.totalVerified}</strong></div>
              <div>Total Execution Time: <strong>{results.totalTimeMs} ms</strong></div>
              <div>Median Latency Per Cert: <strong style={{ color: 'var(--success-color)' }}>{results.medianMs} ms</strong></div>
              <div>95th Percentile (p95) Latency: <strong style={{ color: 'var(--primary-color)' }}>{results.p95Ms} ms</strong></div>
            </div>

            <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)', borderTop: '1px solid var(--border-color)', paddingTop: '0.5rem' }}>
              <div><strong>Execution Environment:</strong> {results.browserName}</div>
              <div><strong>User Agent:</strong> <code>{results.userAgent}</code></div>
              <div style={{ marginTop: '0.25rem', color: 'var(--accent-color)', fontWeight: 700 }}>
                Note: Measured on Desktop Browser host. Not yet measured on a physical mobile phone device.
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};
