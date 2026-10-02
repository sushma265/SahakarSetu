import React, { useState, useEffect, useRef } from 'react';
import { Play, Pause, FileText, Film, HardDrive } from 'lucide-react';

interface OfflineVideoPlayerProps {
  lessonTitle: string;
  lessonContent: string;
  courseId: string;
  lessonId: string;
}

export const OfflineVideoPlayer: React.FC<OfflineVideoPlayerProps> = ({
  lessonTitle,
  lessonContent,
  courseId,
  lessonId
}) => {
  const [isPlaying, setIsPlaying] = useState(false);
  const [progress, setProgress] = useState(15);
  const canvasRef = useRef<HTMLCanvasElement | null>(null);
  
  // Real offline detection
  const [isOffline, setIsOffline] = useState(!navigator.onLine);
  useEffect(() => {
    const handleOffline = () => setIsOffline(true);
    const handleOnline = () => setIsOffline(false);
    window.addEventListener('offline', handleOffline);
    window.addEventListener('online', handleOnline);
    return () => {
      window.removeEventListener('offline', handleOffline);
      window.removeEventListener('online', handleOnline);
    };
  }, []);

  // Animate video canvas frame when playing
  useEffect(() => {
    let animId: number;
    let currentProgress = progress;

    const renderFrame = () => {
      const canvas = canvasRef.current;
      if (canvas) {
        const ctx = canvas.getContext('2d');
        if (ctx) {
          // Dark video background
          ctx.fillStyle = '#0F172A';
          ctx.fillRect(0, 0, canvas.width, canvas.height);

          // Subtle grid pattern
          ctx.strokeStyle = '#1E293B';
          ctx.lineWidth = 1;
          for (let x = 0; x < canvas.width; x += 40) {
            ctx.beginPath();
            ctx.moveTo(x, 0);
            ctx.lineTo(x, canvas.height);
            ctx.stroke();
          }

          // Header Bar
          ctx.fillStyle = '#0F766E';
          ctx.fillRect(0, 0, canvas.width, 36);

          ctx.fillStyle = '#FFFFFF';
          ctx.font = 'bold 14px sans-serif';
          ctx.fillText(`NCCT Training Stream — ${lessonTitle}`, 16, 23);

          // Video Content Display
          ctx.fillStyle = '#38BDF8';
          ctx.font = 'bold 22px sans-serif';
          ctx.textAlign = 'center';
          ctx.fillText(lessonTitle, canvas.width / 2, canvas.height / 2 - 20);

          ctx.fillStyle = '#94A3B8';
          ctx.font = '14px sans-serif';
          ctx.fillText(`Path: content/courses/${courseId}/lessons/${lessonId}.mp4`, canvas.width / 2, canvas.height / 2 + 15);

          // Animated Play Indicator
          if (isPlaying) {
            currentProgress = (currentProgress + 0.1) % 100;
            setProgress(currentProgress);

            const now = Date.now() / 300;
            const pulseRadius = 24 + Math.sin(now) * 4;
            ctx.beginPath();
            ctx.arc(canvas.width / 2, canvas.height / 2 + 65, pulseRadius, 0, Math.PI * 2);
            ctx.fillStyle = 'rgba(15, 118, 110, 0.4)';
            ctx.fill();

            ctx.fillStyle = '#10B981';
            ctx.font = 'bold 12px monospace';
            ctx.fillText(`● PLAYING (${currentProgress.toFixed(1)}%)`, canvas.width / 2, canvas.height / 2 + 70);
          } else {
            ctx.fillStyle = '#F59E0B';
            ctx.font = 'bold 12px monospace';
            ctx.fillText(`❚❚ PAUSED`, canvas.width / 2, canvas.height / 2 + 70);
          }

          // Reset text align for safety
          ctx.textAlign = 'left';
        }
      }

      if (isPlaying) {
        animId = requestAnimationFrame(renderFrame);
      }
    };

    renderFrame();

    return () => {
      if (animId) cancelAnimationFrame(animId);
    };
  }, [isPlaying, lessonTitle, courseId, lessonId]);

  return (
    <div style={{
      backgroundColor: '#0F172A',
      borderRadius: '12px',
      overflow: 'hidden',
      boxShadow: '0 4px 12px rgba(0,0,0,0.3)',
      marginBottom: '1.5rem',
      border: '1px solid #334155'
    }}>
      {/* Video Header Badge */}
      <div style={{
        padding: '0.6rem 1rem',
        backgroundColor: '#1E293B',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'space-between',
        borderBottom: '1px solid #334155',
        fontSize: '0.8125rem'
      }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', color: '#38BDF8', fontWeight: 700 }}>
          <Film size={16} />
          <span>Simulated lesson player (demo)</span>
        </div>
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
          {isOffline && (
            <span className="badge badge-success" style={{ display: 'inline-flex', alignItems: 'center', gap: '0.25rem', fontSize: '0.75rem' }}>
              <HardDrive size={12} /> Offline Cache Active
            </span>
          )}
        </div>
      </div>

      {/* Canvas Animated Video Player Display */}
      <div style={{ position: 'relative', width: '100%', height: '320px', backgroundColor: '#000' }}>
        <canvas
          ref={canvasRef}
          width={640}
          height={320}
          style={{ width: '100%', height: '100%', display: 'block' }}
        />

        {/* Big Center Play Overlay Button */}
        {!isPlaying && (
          <button
            onClick={() => setIsPlaying(true)}
            style={{
              position: 'absolute',
              top: '50%',
              left: '50%',
              transform: 'translate(-50%, -50%)',
              backgroundColor: 'rgba(15, 118, 110, 0.9)',
              color: '#FFF',
              border: 'none',
              borderRadius: '50%',
              width: '64px',
              height: '64px',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              cursor: 'pointer',
              boxShadow: '0 4px 14px rgba(0,0,0,0.4)',
              transition: 'transform 0.2s'
            }}
            title="Play Video"
          >
            <Play size={28} style={{ marginLeft: '4px' }} />
          </button>
        )}
      </div>

      {/* Custom Media Controls Bar */}
      <div style={{ padding: '0.75rem 1rem', backgroundColor: '#1E293B', color: '#FFF' }}>
        {/* Progress Bar */}
        <div style={{
          width: '100%',
          height: '6px',
          backgroundColor: '#334155',
          borderRadius: '3px',
          marginBottom: '0.75rem',
          cursor: 'pointer',
          overflow: 'hidden'
        }}
        onClick={(e) => {
          const rect = e.currentTarget.getBoundingClientRect();
          const clickX = e.clientX - rect.left;
          const newPct = (clickX / rect.width) * 100;
          setProgress(newPct);
        }}>
          <div style={{
            width: `${progress}%`,
            height: '100%',
            backgroundColor: '#0F766E',
            transition: 'width 0.1s linear'
          }} />
        </div>

        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', flexWrap: 'wrap', gap: '0.5rem' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem' }}>
            <button
              onClick={() => setIsPlaying(!isPlaying)}
              style={{
                backgroundColor: 'var(--primary-color)',
                color: '#FFF',
                border: 'none',
                borderRadius: '6px',
                padding: '0.4rem 0.8rem',
                display: 'flex',
                alignItems: 'center',
                gap: '0.35rem',
                fontSize: '0.8125rem',
                fontWeight: 700,
                cursor: 'pointer'
              }}
            >
              {isPlaying ? <Pause size={14} /> : <Play size={14} />}
              {isPlaying ? 'Pause' : 'Play Video'}
            </button>
            <span style={{ fontSize: '0.75rem', color: '#94A3B8', fontFamily: 'monospace' }}>
              {(progress * 0.05).toFixed(2)} / 5:00 min
            </span>
          </div>
        </div>
      </div>

      {/* Lesson Description & Text Summary */}
      <div style={{ padding: '1rem', borderTop: '1px solid #334155', backgroundColor: '#0F172A' }}>
        <h5 style={{ fontSize: '0.875rem', fontWeight: 700, color: '#F8FAFC', marginBottom: '0.35rem', display: 'flex', alignItems: 'center', gap: '0.35rem' }}>
          <FileText size={14} color="#0F766E" /> Lesson Overview & Notes
        </h5>
        <p style={{ fontSize: '0.8125rem', color: '#94A3B8', margin: 0, lineHeight: 1.5 }}>
          {lessonContent}
        </p>
      </div>
    </div>
  );
};
