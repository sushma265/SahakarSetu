import React from 'react';
import { Wifi, WifiOff, RefreshCw, ShieldCheck, UserCheck, BookOpen, Building2, BarChart3, Briefcase, FileCheck, HelpCircle, Globe } from 'lucide-react';
import { SyncStatus } from '../services/syncService';
import { useLanguage, SupportedLanguage } from '../i18n/LanguageContext';

interface NavbarProps {
  currentRole: string;
  onSelectRole: (role: string) => void;
  syncStatus: SyncStatus;
  onToggleNetwork: () => void;
  onTriggerSync: () => void;
  onLogout?: () => void;
}

export const Navbar: React.FC<NavbarProps> = ({
  currentRole,
  onSelectRole,
  syncStatus,
  onToggleNetwork,
  onTriggerSync,
  onLogout
}) => {
  const { lang, setLang, t } = useLanguage();

  return (
    <header style={{
      backgroundColor: 'var(--surface-color)',
      borderBottom: '1px solid var(--border-color)',
      padding: '0.75rem 1rem',
      position: 'sticky',
      top: 0,
      zIndex: 100,
      boxShadow: 'var(--shadow-sm)'
    }}>
      <div style={{
        maxWidth: '1200px',
        margin: '0 auto',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'space-between',
        flexWrap: 'wrap',
        gap: '0.75rem'
      }}>
        {/* Brand */}
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.625rem' }}>
          <div style={{
            backgroundColor: 'var(--primary-color)',
            color: '#FFF',
            padding: '0.5rem',
            borderRadius: '8px',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center'
          }}>
            <ShieldCheck size={24} />
          </div>
          <div>
            <h1 style={{ fontSize: '1.25rem', fontWeight: 800, color: 'var(--primary-color)', margin: 0, lineHeight: 1.2 }}>
              {t('app_title')}
            </h1>
            <span style={{ fontSize: '0.75rem', color: 'var(--text-muted)', fontWeight: 600 }}>
              Prototype for SIH26087 (not an official NCCT system)
            </span>
          </div>
        </div>

        {/* Role Switcher Navigation Tabs */}
        <nav style={{ display: 'flex', gap: '0.25rem', overflowX: 'auto', paddingBottom: '2px' }}>
          <button
            className={currentRole === 'trainee' ? 'btn-primary' : 'btn-secondary'}
            onClick={() => onSelectRole('trainee')}
            style={{ height: '40px', minHeight: '40px', padding: '0 0.75rem', fontSize: '0.875rem' }}
          >
            <UserCheck size={16} style={{ marginRight: '4px' }} /> {t('trainee_tab')}
          </button>
          <button
            className={currentRole === 'trainer' ? 'btn-primary' : 'btn-secondary'}
            onClick={() => onSelectRole('trainer')}
            style={{ height: '40px', minHeight: '40px', padding: '0 0.75rem', fontSize: '0.875rem' }}
          >
            <BookOpen size={16} style={{ marginRight: '4px' }} /> {t('trainer_tab')}
          </button>
          <button
            className={currentRole === 'institution' ? 'btn-primary' : 'btn-secondary'}
            onClick={() => onSelectRole('institution')}
            style={{ height: '40px', minHeight: '40px', padding: '0 0.75rem', fontSize: '0.875rem' }}
          >
            <Building2 size={16} style={{ marginRight: '4px' }} /> {t('hub_tab')}
          </button>
          <button
            className={currentRole === 'admin' ? 'btn-primary' : 'btn-secondary'}
            onClick={() => onSelectRole('admin')}
            style={{ height: '40px', minHeight: '40px', padding: '0 0.75rem', fontSize: '0.875rem' }}
          >
            <BarChart3 size={16} style={{ marginRight: '4px' }} /> {t('admin_tab')}
          </button>
          <button
            className={currentRole === 'employer' ? 'btn-primary' : 'btn-secondary'}
            onClick={() => onSelectRole('employer')}
            style={{ height: '40px', minHeight: '40px', padding: '0 0.75rem', fontSize: '0.875rem' }}
          >
            <Briefcase size={16} style={{ marginRight: '4px' }} /> {t('employer_tab')}
          </button>
          <button
            className={currentRole === 'verify' ? 'btn-primary' : 'btn-secondary'}
            onClick={() => onSelectRole('verify')}
            style={{ height: '40px', minHeight: '40px', padding: '0 0.75rem', fontSize: '0.875rem' }}
          >
            <FileCheck size={16} style={{ marginRight: '4px' }} /> {t('verify_tab')}
          </button>
        </nav>

        {/* Controls: Language Switcher + Network & Sync */}
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
          {/* Visible Language Switcher */}
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.25rem', backgroundColor: 'var(--bg-color)', padding: '0.25rem 0.5rem', borderRadius: '20px', border: '1px solid var(--border-color)' }}>
            <Globe size={14} color="var(--primary-color)" />
            <select
              aria-label="Language Selector"
              value={lang}
              onChange={(e) => setLang(e.target.value as SupportedLanguage)}
              style={{ border: 'none', background: 'transparent', fontSize: '0.8125rem', fontWeight: 700, cursor: 'pointer' }}
            >
              <option value="en">English</option>
              <option value="hi">हिंदी (Hindi)</option>
            </select>
          </div>

          <button
            onClick={onToggleNetwork}
            className={syncStatus.isOnline ? 'badge-success' : 'badge-warning'}
            style={{
              cursor: 'pointer',
              border: '1px solid var(--border-color)',
              padding: '0.35rem 0.75rem',
              borderRadius: '20px',
              fontWeight: 700
            }}
            title="Click to toggle Network Switch (Simulate disconnect)"
          >
            {syncStatus.isOnline ? (
              <>
                <Wifi size={14} style={{ marginRight: '4px' }} /> ONLINE MODE
              </>
            ) : (
              <>
                <WifiOff size={14} style={{ marginRight: '4px' }} /> OFFLINE MODE
              </>
            )}
          </button>

          <button
            onClick={onTriggerSync}
            disabled={syncStatus.syncing || !syncStatus.isOnline}
            className="btn-secondary"
            style={{ height: '36px', minHeight: '36px', width: '36px', padding: 0 }}
            title="Manual Sync"
          >
            <RefreshCw size={16} className={syncStatus.syncing ? 'spin' : ''} />
          </button>

          {onLogout && (
            <button
              onClick={onLogout}
              className="btn-secondary"
              style={{ height: '36px', padding: '0 0.75rem', fontSize: '0.875rem' }}
            >
              Logout
            </button>
          )}
        </div>
      </div>
    </header>
  );
};
