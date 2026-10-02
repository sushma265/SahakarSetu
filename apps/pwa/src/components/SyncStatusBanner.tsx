import React, { useState } from 'react';
import { Database, Download, Upload, CheckCircle2, AlertTriangle, RefreshCw } from 'lucide-react';
import { SyncStatus, syncService } from '../services/syncService';

interface SyncStatusBannerProps {
  syncStatus: SyncStatus;
  onRefresh: () => void;
}

export const SyncStatusBanner: React.FC<SyncStatusBannerProps> = ({ syncStatus, onRefresh }) => {
  const [showExportModal, setShowExportModal] = useState(false);
  const [showImportModal, setShowImportModal] = useState(false);
  const [exportJson, setExportJson] = useState('');
  const [importJson, setImportJson] = useState('');
  const [importMessage, setImportMessage] = useState<string | null>(null);

  const handleExport = async () => {
    const json = await syncService.exportBundleJSON();
    setExportJson(json);
    setShowExportModal(true);
  };

  const handleCopyExport = () => {
    navigator.clipboard.writeText(exportJson);
    alert('Event Bundle copied to clipboard! You can paste or save to USB drive.');
  };

  const handleDownloadExportFile = () => {
    const blob = new Blob([exportJson], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `sahakarsetu_bundle_${Date.now()}.json`;
    a.click();
  };

  const handleImportSubmit = async () => {
    try {
      setImportMessage(null);
      const res = await syncService.importBundleJSON(importJson);
      setImportMessage(`Successfully imported ${res.added} new events (total in bundle: ${res.total}).`);
      onRefresh();
    } catch (err: any) {
      setImportMessage(`Error importing bundle: ${err.message}`);
    }
  };

  return (
    <div style={{
      backgroundColor: 'var(--surface-color)',
      borderBottom: '1px solid var(--border-color)',
      padding: '0.625rem 1rem',
      fontSize: '0.875rem'
    }}>
      <div style={{
        maxWidth: '1200px',
        margin: '0 auto',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'space-between',
        flexWrap: 'wrap',
        gap: '0.5rem'
      }}>
        {/* Status Pills */}
        <div style={{ display: 'flex', alignItems: 'center', gap: '1rem', flexWrap: 'wrap' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.35rem' }}>
            <Database size={16} color="var(--primary-color)" />
            <span>
              Pending Events: <strong style={{ color: syncStatus.pendingCount > 0 ? 'var(--accent-color)' : 'var(--success-color)' }}>
                {syncStatus.pendingCount}
              </strong>
            </span>
          </div>

          <div style={{ display: 'flex', alignItems: 'center', gap: '0.35rem' }}>
            <CheckCircle2 size={16} color="var(--success-color)" />
            <span>
              Last Sync: <strong>{syncStatus.lastSyncTime || 'Not synced yet'}</strong>
            </span>
          </div>

          {syncStatus.conflictsResolvedCount > 0 && (
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.35rem' }}>
              <AlertTriangle size={16} color="var(--accent-color)" />
              <span className="badge badge-warning">
                {syncStatus.conflictsResolvedCount} Conflicts Flagged/Resolved
              </span>
            </div>
          )}
        </div>

        {/* Bundle Import / Export Store-and-Forward Controls */}
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
          <button
            onClick={handleExport}
            className="btn-secondary"
            style={{ height: '32px', minHeight: '32px', padding: '0 0.625rem', fontSize: '0.8125rem' }}
            title="Export signed event bundle to USB / Trainer phone"
          >
            <Download size={14} style={{ marginRight: '4px' }} /> Export Bundle
          </button>

          <button
            onClick={() => setShowImportModal(true)}
            className="btn-secondary"
            style={{ height: '32px', minHeight: '32px', padding: '0 0.625rem', fontSize: '0.8125rem' }}
            title="Import event bundle from USB / Trainer phone"
          >
            <Upload size={14} style={{ marginRight: '4px' }} /> Import Bundle
          </button>
        </div>
      </div>

      {/* Export Modal */}
      {showExportModal && (
        <div style={{
          position: 'fixed', inset: 0, backgroundColor: 'rgba(0,0,0,0.5)',
          display: 'flex', alignItems: 'center', justifyContent: 'center', zIndex: 1000, padding: '1rem'
        }}>
          <div className="card" style={{ maxWidth: '600px', width: '100%', maxHeight: '90vh', overflowY: 'auto' }}>
            <h3 style={{ fontSize: '1.25rem', fontWeight: 700, marginBottom: '0.5rem' }}>
              Export Event Bundle (Store-and-Forward)
            </h3>
            <p style={{ fontSize: '0.875rem', color: 'var(--text-muted)', marginBottom: '1rem' }}>
              Carry offline event records between village sites via USB drive or Bluetooth transfer.
            </p>
            <textarea
              readOnly
              value={exportJson}
              rows={10}
              style={{ width: '100%', fontFamily: 'monospace', fontSize: '0.75rem', padding: '0.5rem', marginBottom: '1rem', border: '1px solid var(--border-color)', borderRadius: '6px' }}
            />
            <div style={{ display: 'flex', gap: '0.5rem', justifyContent: 'flex-end' }}>
              <button className="btn-secondary" onClick={() => setShowExportModal(false)}>Close</button>
              <button className="btn-secondary" onClick={handleCopyExport}>Copy to Clipboard</button>
              <button className="btn-primary" onClick={handleDownloadExportFile}>Save .json File</button>
            </div>
          </div>
        </div>
      )}

      {/* Import Modal */}
      {showImportModal && (
        <div style={{
          position: 'fixed', inset: 0, backgroundColor: 'rgba(0,0,0,0.5)',
          display: 'flex', alignItems: 'center', justifyContent: 'center', zIndex: 1000, padding: '1rem'
        }}>
          <div className="card" style={{ maxWidth: '600px', width: '100%', maxHeight: '90vh', overflowY: 'auto' }}>
            <h3 style={{ fontSize: '1.25rem', fontWeight: 700, marginBottom: '0.5rem' }}>
              Import Event Bundle (Store-and-Forward)
            </h3>
            <p style={{ fontSize: '0.875rem', color: 'var(--text-muted)', marginBottom: '1rem' }}>
              Paste JSON contents of event bundle brought from trainer phone or USB drive.
            </p>
            <textarea
              value={importJson}
              onChange={e => setImportJson(e.target.value)}
              placeholder="Paste event bundle JSON here..."
              rows={8}
              style={{ width: '100%', fontFamily: 'monospace', fontSize: '0.75rem', padding: '0.5rem', marginBottom: '1rem', border: '1px solid var(--border-color)', borderRadius: '6px' }}
            />
            {importMessage && (
              <div style={{
                padding: '0.5rem',
                borderRadius: '6px',
                marginBottom: '1rem',
                backgroundColor: importMessage.startsWith('Error') ? 'var(--danger-light)' : 'var(--success-light)',
                color: importMessage.startsWith('Error') ? 'var(--danger-color)' : 'var(--success-color)',
                fontSize: '0.875rem'
              }}>
                {importMessage}
              </div>
            )}
            <div style={{ display: 'flex', gap: '0.5rem', justifyContent: 'flex-end' }}>
              <button className="btn-secondary" onClick={() => { setShowImportModal(false); setImportMessage(null); }}>Close</button>
              <button className="btn-primary" onClick={handleImportSubmit}>Merge Bundle Events</button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
