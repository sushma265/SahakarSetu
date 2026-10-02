import React, { useState } from 'react';
import { Upload, Sparkles, CheckCircle, Edit3, Send, FileText, Globe } from 'lucide-react';
import { MockAIProvider, GeneratedCourseDraft } from '../services/aiService';
import { localEngine } from '../services/localEngine';
import { EventType } from '@protocol/events';

export const TrainerCourseBuilder: React.FC = () => {
  const [inputText, setInputText] = useState('');
  const [isGenerating, setIsGenerating] = useState(false);
  const [draft, setDraft] = useState<GeneratedCourseDraft | null>(null);
  const [isApproved, setIsApproved] = useState(false);
  const [publishStatus, setPublishStatus] = useState<string | null>(null);

  const handleGenerateDraft = async () => {
    if (!inputText.trim()) {
      alert('Please paste course text or upload document first.');
      return;
    }
    setIsGenerating(true);
    setPublishStatus(null);
    try {
      const provider = new MockAIProvider();
      const generated = await provider.generateDraft(inputText);
      setDraft(generated);
      setIsApproved(false);
    } catch (err: any) {
      alert('Generation failed: ' + err.message);
    } finally {
      setIsGenerating(false);
    }
  };

  const handlePublishPack = async () => {
    if (!draft || !isApproved) return;

    // Create course signed pack event
    await localEngine.createAndIngestEvent(
      'trainer_01',
      'prog_ncct_01',
      EventType.PROFILE_UPDATED, // Or custom course publish event
      {
        action: 'COURSE_PACK_PUBLISHED',
        course_title: draft.title_en,
        version: '1.0.0-delta',
        draft_content: draft,
        published_at: new Date().toISOString()
      }
    );

    setPublishStatus('Signed Pack v1.0.0-delta successfully published to Local Hub & Cloud! Delta update distributed to peer devices.');
  };

  return (
    <div style={{ maxWidth: '1000px', margin: '1.5rem auto', padding: '0 1rem' }}>
      <div className="card">
        <h2 style={{ fontSize: '1.5rem', fontWeight: 800, color: 'var(--primary-color)', marginBottom: '0.5rem' }}>
          Trainer AI Course & Assessment Builder
        </h2>
        <p style={{ fontSize: '0.875rem', color: 'var(--text-muted)', marginBottom: '1rem' }}>
          Upload PDF/text or paste curriculum content. Generate bilingual course summary, MCQs, and Hindi translation with human review approval before signed publishing.
        </p>

        {/* Upload / Input Area */}
        <div style={{ marginBottom: '1.5rem' }}>
          <label style={{ display: 'block', fontWeight: 700, marginBottom: '0.5rem' }}>
            Source Curriculum Text / Transcript:
          </label>
          <textarea
            value={inputText}
            onChange={e => setInputText(e.target.value)}
            rows={5}
            placeholder="Paste syllabus, PACS guidelines, or financial literacy module content here..."
            style={{ width: '100%', padding: '0.75rem', borderRadius: '8px', border: '1px solid var(--border-color)', marginBottom: '0.75rem' }}
          />

          <div style={{ display: 'flex', gap: '0.5rem', flexWrap: 'wrap' }}>
            <button
              className="btn-primary"
              onClick={handleGenerateDraft}
              disabled={isGenerating}
            >
              <Sparkles size={16} style={{ marginRight: '6px' }} />
              {isGenerating ? 'Generating Bilingual Draft...' : 'Generate Draft (Summary + 5 MCQs + Hindi)'}
            </button>
            <button
              className="btn-secondary"
              onClick={() => setInputText('Primary Agricultural Credit Societies (PACS) Governance and Digital Ledger Management guidelines issued by Ministry of Cooperation, NCCT, VAMNICOM 2026.')}
            >
              <FileText size={16} style={{ marginRight: '6px' }} /> Load Sample PACS Curriculum
            </button>
          </div>
        </div>
      </div>

      {/* Human Review Screen */}
      {draft && (
        <div className="card" style={{ border: '2px solid var(--primary-color)' }}>
          <div className="badge badge-warning" style={{ marginBottom: '1rem' }}>
            Human Review Required — AI output is never published automatically
          </div>

          <h3 style={{ fontSize: '1.25rem', fontWeight: 800, marginBottom: '0.75rem' }}>
            {draft.title_en}
          </h3>

          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1rem', marginBottom: '1.5rem' }}>
            <div style={{ padding: '1rem', backgroundColor: 'var(--bg-color)', borderRadius: '8px' }}>
              <h4 style={{ fontWeight: 700, marginBottom: '0.5rem' }}>English Transcript Summary</h4>
              <p style={{ fontSize: '0.875rem' }}>{draft.summary_en}</p>
            </div>
            <div style={{ padding: '1rem', backgroundColor: 'var(--bg-color)', borderRadius: '8px' }}>
              <h4 style={{ fontWeight: 700, marginBottom: '0.5rem' }}>हिंदी अनुवाद (Hindi Translation)</h4>
              <p style={{ fontSize: '0.875rem' }}>{draft.summary_hi}</p>
            </div>
          </div>

          {/* Generated MCQs Review List */}
          <h4 style={{ fontSize: '1.125rem', fontWeight: 700, marginBottom: '0.75rem' }}>
            Generated Assessment MCQs (5 Questions):
          </h4>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem', marginBottom: '1.5rem' }}>
            {draft.mcqs.map((q, i) => (
              <div key={q.id} style={{ padding: '0.75rem', borderRadius: '8px', border: '1px solid var(--border-color)' }}>
                <strong>Q{i + 1}. {q.question_en}</strong>
                <br />
                <span style={{ fontSize: '0.875rem', color: 'var(--text-muted)' }}>({q.question_hi})</span>
                <ul style={{ marginTop: '0.5rem', paddingLeft: '1.25rem', fontSize: '0.875rem' }}>
                  {q.options_en.map((opt, optIdx) => (
                    <li key={optIdx} style={{ color: optIdx === q.correct_index ? 'var(--success-color)' : 'inherit', fontWeight: optIdx === q.correct_index ? 700 : 400 }}>
                      {opt} {optIdx === q.correct_index ? ' (Correct Answer)' : ''}
                    </li>
                  ))}
                </ul>
              </div>
            ))}
          </div>

          {/* Review Approval Checkbox & Publish Button */}
          <div style={{ padding: '1rem', borderRadius: '8px', backgroundColor: 'var(--surface-color)', border: '1px solid var(--border-color)', marginBottom: '1rem' }}>
            <label style={{ display: 'flex', alignItems: 'center', gap: '0.75rem', cursor: 'pointer', fontWeight: 700 }}>
              <input
                type="checkbox"
                checked={isApproved}
                onChange={e => setIsApproved(e.target.checked)}
                style={{ width: '20px', height: '20px' }}
              />
              I have reviewed and approved the AI-generated course summary and 5 MCQs.
            </label>
          </div>

          <button
            className="btn-primary"
            disabled={!isApproved}
            onClick={handlePublishPack}
            style={{ width: '100%', minHeight: '48px', fontSize: '1rem' }}
          >
            <Send size={18} style={{ marginRight: '8px' }} /> Publish Signed Course Pack (v1.0.0-delta)
          </button>

          {publishStatus && (
            <div style={{ marginTop: '1rem', padding: '1rem', borderRadius: '8px', backgroundColor: 'var(--success-light)', color: 'var(--success-color)', fontWeight: 700 }}>
              {publishStatus}
            </div>
          )}
        </div>
      )}
    </div>
  );
};
