import React from 'react';
import { Sparkles } from 'lucide-react';

interface RoadmapBadgeProps {
  featureName: string;
}

export const RoadmapBadge: React.FC<RoadmapBadgeProps> = ({ featureName }) => {
  return (
    <div style={{
      display: 'inline-flex',
      alignItems: 'center',
      gap: '0.35rem',
      backgroundColor: 'var(--accent-light)',
      color: 'var(--accent-color)',
      padding: '0.25rem 0.625rem',
      borderRadius: '9999px',
      fontSize: '0.75rem',
      fontWeight: 700,
      border: '1px solid var(--accent-color)',
      marginBottom: '0.5rem'
    }}>
      <Sparkles size={12} />
      <span>Roadmap Feature (Static Mock): {featureName}</span>
    </div>
  );
};
