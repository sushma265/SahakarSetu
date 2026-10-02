import React, { useState } from 'react';
import { HelpCircle, Send, BookOpen, Briefcase, Sparkles } from 'lucide-react';

interface RecommendedJob {
  id: string;
  title: string;
  cooperative: string;
  required_skills: string[];
  location: string;
}

export const CareerAssistant: React.FC = () => {
  const [query, setQuery] = useState('');
  const [messages, setMessages] = useState<Array<{ sender: 'user' | 'assistant'; text: string; jobs?: RecommendedJob[] }>>([
    {
      sender: 'assistant',
      text: 'Namaste! I am your NCCT Cooperative Career Assistant. Ask me about training courses, job opportunities in PACS/Dairy Cooperatives, or required skills!'
    }
  ]);

  const jobCatalog: RecommendedJob[] = [
    { id: 'job_1', title: 'PACS Junior Accountant', cooperative: 'District Central Cooperative Bank', required_skills: ['Digital Financial Literacy', 'PACS Accounting'], location: 'Chandigarh' },
    { id: 'job_2', title: 'Dairy Procurement Supervisor', cooperative: 'State Milk Producers Federation', required_skills: ['Digital Financial Literacy', 'Supply Chain Management'], location: 'Patna' },
    { id: 'job_3', title: 'SHG Loan Facilitator', cooperative: 'Rural Cooperative Society', required_skills: ['SHG Credit Management', 'Digital Payments'], location: 'Lucknow' }
  ];

  const handleSend = () => {
    if (!query.trim()) return;
    const q = query.trim();
    const newMsgs = [...messages, { sender: 'user' as const, text: q }];
    setQuery('');

    // Rule-based retrieval over catalog
    let responseText = '';
    let matchedJobs: RecommendedJob[] = [];

    if (q.toLowerCase().includes('accountant') || q.toLowerCase().includes('pacs')) {
      responseText = 'For PACS Junior Accountant roles, NCCT recommends completing "Digital Financial Literacy" and "PACS Accounting". Here are matching openings:';
      matchedJobs = jobCatalog.filter(j => j.title.includes('PACS') || j.required_skills.includes('PACS Accounting'));
    } else if (q.toLowerCase().includes('dairy') || q.toLowerCase().includes('milk')) {
      responseText = 'Dairy cooperatives require skills in Digital Financial Literacy and Supply Chain Management. Available positions:';
      matchedJobs = jobCatalog.filter(j => j.title.includes('Dairy'));
    } else {
      responseText = 'Here are recommended cooperative employment openings based on your completed NCCT training credentials:';
      matchedJobs = jobCatalog;
    }

    setMessages([...newMsgs, { sender: 'assistant', text: responseText, jobs: matchedJobs }]);
  };

  return (
    <div style={{ maxWidth: '800px', margin: '1.5rem auto', padding: '0 1rem' }}>
      <div className="card">
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem', marginBottom: '0.5rem' }}>
          <HelpCircle size={28} color="var(--primary-color)" />
          <h2 style={{ fontSize: '1.5rem', fontWeight: 800 }}>
            Cooperative Career & Course Assistant
          </h2>
        </div>
        <p style={{ fontSize: '0.875rem', color: 'var(--text-muted)', marginBottom: '1rem' }}>
          Rule-based career retrieval system mapping NCCT course completions to rural cooperative employment opportunities.
        </p>

        {/* Chat History Container */}
        <div style={{
          height: '340px',
          overflowY: 'auto',
          padding: '1rem',
          backgroundColor: 'var(--bg-color)',
          borderRadius: '8px',
          border: '1px solid var(--border-color)',
          display: 'flex',
          flexDirection: 'column',
          gap: '1rem',
          marginBottom: '1rem'
        }}>
          {messages.map((m, idx) => (
            <div
              key={idx}
              style={{
                alignSelf: m.sender === 'user' ? 'flex-end' : 'flex-start',
                maxWidth: '85%',
                backgroundColor: m.sender === 'user' ? 'var(--primary-color)' : '#FFFFFF',
                color: m.sender === 'user' ? '#FFFFFF' : 'var(--text-main)',
                padding: '0.75rem 1rem',
                borderRadius: '12px',
                boxShadow: 'var(--shadow-sm)',
                fontSize: '0.875rem'
              }}
            >
              <div>{m.text}</div>
              {m.jobs && m.jobs.length > 0 && (
                <div style={{ marginTop: '0.75rem', display: 'flex', flexDirection: 'column', gap: '0.5rem' }}>
                  {m.jobs.map(j => (
                    <div key={j.id} style={{ padding: '0.5rem', backgroundColor: 'var(--bg-color)', borderRadius: '6px', border: '1px solid var(--border-color)', color: 'var(--text-main)' }}>
                      <strong style={{ color: 'var(--primary-color)' }}>{j.title}</strong> - {j.cooperative} ({j.location})
                      <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)', marginTop: '2px' }}>
                        Required: {j.required_skills.join(', ')}
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </div>
          ))}
        </div>

        {/* Input Bar */}
        <div style={{ display: 'flex', gap: '0.5rem' }}>
          <input
            type="text"
            placeholder="Ask about PACS accounting jobs or recommended courses..."
            value={query}
            onChange={e => setQuery(e.target.value)}
            onKeyDown={e => e.key === 'Enter' && handleSend()}
            style={{ flex: 1, padding: '0.75rem', borderRadius: '8px', border: '1px solid var(--border-color)' }}
          />
          <button className="btn-primary" onClick={handleSend}>
            <Send size={16} />
          </button>
        </div>
      </div>
    </div>
  );
};
