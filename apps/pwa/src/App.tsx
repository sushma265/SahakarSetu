import React, { useState, useEffect } from 'react';
import { Navbar } from './components/Navbar';
import { SyncStatusBanner } from './components/SyncStatusBanner';
import { syncService, SyncStatus } from './services/syncService';
import { db } from './db/database';
import { localEngine } from './services/localEngine';
import { EventType } from '@protocol/events';

// Pages
import { TraineeDashboard } from './pages/TraineeDashboard';
import { TrainerCourseBuilder } from './pages/TrainerCourseBuilder';
import { InstitutionSession } from './pages/InstitutionSession';
import { AdminDashboard } from './pages/AdminDashboard';
import { EmployerSearch } from './pages/EmployerSearch';
import { OfflineVerifyPage } from './pages/OfflineVerifyPage';
import { BenchmarkPage } from './pages/BenchmarkPage';
import { CareerAssistant } from './pages/CareerAssistant';
import { RoadmapPages } from './pages/RoadmapPages';
import { AuthPage } from './pages/AuthPage';

import { LanguageProvider } from './i18n/LanguageContext';

export const AppContent: React.FC = () => {
  const [token, setToken] = useState(localStorage.getItem('sahakar_token') || '');
  const [currentRole, setCurrentRole] = useState(localStorage.getItem('sahakar_role') || 'trainee');
  const [userId, setUserId] = useState(localStorage.getItem('sahakar_userId') || '');
  const [username, setUsername] = useState(localStorage.getItem('sahakar_username') || '');
  const [showVerify, setShowVerify] = useState(window.location.pathname === '/verify');
  
  const handleLogin = (newToken: string, newRole: string, newUserId: string, newUsername: string) => {
    localStorage.setItem('sahakar_token', newToken);
    localStorage.setItem('sahakar_role', newRole);
    localStorage.setItem('sahakar_userId', newUserId);
    localStorage.setItem('sahakar_username', newUsername);
    setToken(newToken);
    setCurrentRole(newRole);
    setUserId(newUserId);
    setUsername(newUsername);
  };

  const handleLogout = () => {
    localStorage.removeItem('sahakar_token');
    localStorage.removeItem('sahakar_role');
    localStorage.removeItem('sahakar_userId');
    localStorage.removeItem('sahakar_username');
    setToken('');
  };

  const [syncStatus, setSyncStatus] = useState<SyncStatus>({
    isOnline: true,
    hubUrl: (import.meta.env.VITE_HUB_URL || 'http://localhost:8000'),
    cloudUrl: (import.meta.env.VITE_CLOUD_URL || 'http://localhost:8001'),
    pendingCount: 0,
    lastSyncTime: null,
    conflictsResolvedCount: 0,
    syncing: false,
    error: null
  });

  useEffect(() => {
    seedInitialData();
    const unsubscribe = syncService.subscribe(status => setSyncStatus(status));
    return () => unsubscribe();
  }, []);

  const seedInitialData = async () => {
    const existingCourse = await db.courses.get('course_dfl');
    if (!existingCourse) {
      // Seed default course
      await db.courses.put({
        course_id: 'course_dfl',
        title_en: 'Digital Financial Literacy for PACS & Rural Cooperatives',
        title_hi: 'पैक्स एवं ग्रामीण सहकारिताओं के लिए डिजिटल वित्तीय साक्षरता',
        description_en: 'Comprehensive guide to UPI cashbook accounting, PACS digital governance, and offline verifiable transaction event logging.',
        description_hi: 'यूपीआई रोकड़ बही लेखांकन, पैक्स डिजिटल शासन और ऑफ़लाइन सत्यापनीय लेनदेन इवेंट लॉगिंग की विस्तृत मार्गदर्शिका।',
        lessons: [
          {
            lesson_id: 'lesson_1',
            title_en: '1. Introduction to PACS Digital Governance',
            title_hi: '1. पैक्स डिजिटल शासन का परिचय',
            content_type: 'video',
            content_en: 'Welcome to PACS Digital Operations. Learn how to maintain offline verifiable cashbooks and record member transactions securely.',
            content_hi: 'पैक्स डिजिटल संचालन में आपका स्वागत है। जानें कि ऑफ़लाइन सत्यापनीय रोकड़ बही कैसे बनाए रखें और सदस्य लेनदेन को सुरक्षित रूप से रिकॉर्ड करें।'
          },
          {
            lesson_id: 'lesson_2',
            title_en: '2. Daily Cashbook Reconciliation & Event Logging',
            title_hi: '2. दैनिक रोकड़ बही समाधान एवं इवेंट लॉगिंग',
            content_type: 'text',
            content_en: 'Daily reconciliation must record every transaction as an immutable event with HLC timestamp and learner Ed25519 signature.',
            content_hi: 'दैनिक समाधान में HLC टाइमस्टैम्प और शिक्षार्थी Ed25519 हस्ताक्षर के साथ प्रत्येक लेनदेन को एक अपरिवर्तनीय इवेंट के रूप में रिकॉर्ड करना अनिवार्य है।'
          },
          {
            lesson_id: 'lesson_3',
            title_en: '3. Offline Verifiable Certificate Generation',
            title_hi: '3. ऑफ़लाइन सत्यापनीय प्रमाणपत्र निर्माण',
            content_type: 'pdf',
            content_en: 'Learn how Ed25519 signatures allow third-party offline verification without internet access or centralized database lookups.',
            content_hi: 'जानें कि कैसे Ed25519 हस्ताक्षर इंटरनेट या केंद्रीय डेटाबेस लुकअप के बिना तीसरे पक्ष के ऑफ़लाइन सत्यापन की अनुमति देते हैं।'
          }
        ],
        quiz: {
          quiz_id: 'quiz_dfl_01',
          title: 'Digital Financial Literacy End-Module Assessment',
          questions: [
            {
              id: 'q1',
              question_en: 'What is the primary purpose of a PACS cashbook?',
              question_hi: 'PACS कैशबुक का मुख्य उद्देश्य क्या है?',
              options_en: ['Record daily transactions', 'Store seeds', 'Manage employee attendance', 'Calculate crop yield'],
              options_hi: ['दैनिक लेनदेन रिकॉर्ड करना', 'बीज भंडारित करना', 'कर्मचारी उपस्थिति प्रबंधित करना', 'फसल उपज की गणना करना'],
              correct_index: 0
            },
            {
              id: 'q2',
              question_en: 'Why is daily reconciliation important?',
              question_hi: 'दैनिक मिलान (reconciliation) क्यों महत्वपूर्ण है?',
              options_en: ['To pay taxes', 'To detect errors and fraud early', 'To increase membership', 'To apply for loans'],
              options_hi: ['कर चुकाने के लिए', 'त्रुटियों और धोखाधड़ी का जल्दी पता लगाने के लिए', 'सदस्यता बढ़ाने के लिए', 'ऋण के लिए आवेदन करने के लिए'],
              correct_index: 1
            },
            {
              id: 'q3',
              question_en: 'Why are training events cryptographically signed on the local hub?',
              question_hi: 'स्थानीय हब पर प्रशिक्षण घटनाओं को क्रिप्टोग्राफ़िक रूप से क्यों हस्ताक्षरित किया जाता है?',
              options_en: ['To save storage space', 'To make the app run faster', 'To prevent tampering when synced offline', 'To translate content automatically'],
              options_hi: ['स्टोरेज स्पेस बचाने के लिए', 'ऐप को तेज़ बनाने के लिए', 'ऑफ़लाइन सिंक करते समय छेड़छाड़ को रोकने के लिए', 'सामग्री का स्वचालित रूप से अनुवाद करने के लिए'],
              correct_index: 2
            }
          ]
        }
      });
    }

    // Seed learner 1
    const l1 = await db.learners.get('learner_1');
    if (!l1) {
      await db.learners.put({
        learner_id: userId || 'learner_1',
        name: username || 'Ramesh Kumar',
        phone: '+919876543210',
        institution_id: 'RICM Chandigarh',
        public_key: '9cf27170fa4d173d1f3b0631efb702ec947dfedfbfa2efd9dd9be117565d70f0',
        private_key_hex: '1a2b3c4d5e6f708192a3b4c5d6e7f8091a2b3c4d5e6f708192a3b4c5d6e7f809',
        created_at: Date.now()
      });

      // Emit registration event
      await localEngine.createAndIngestEvent(
        'learner_1',
        'prog_ncct_01',
        EventType.LEARNER_REGISTERED,
        {
          name: username || 'Ramesh Kumar',
          phone: '+919876543210',
          institution_id: 'RICM Chandigarh',
          public_key: '9cf27170fa4d173d1f3b0631efb702ec947dfedfbfa2efd9dd9be117565d70f0'
        }
      );
    }
  };

  const handleToggleNetwork = () => {
    syncService.setOnlineMode(!syncStatus.isOnline);
  };

  const handleTriggerSync = () => {
    syncService.triggerSync();
  };

  return (
    <div style={{ minHeight: '100vh', display: 'flex', flexDirection: 'column' }}>
      {!token ? (
        showVerify ? (
          <div>
            <div style={{ padding: '1rem' }}>
              <button className="btn-secondary" onClick={() => setShowVerify(false)}>Back to Login</button>
            </div>
            <OfflineVerifyPage />
          </div>
        ) : (
          <AuthPage onLogin={handleLogin} onGoVerify={() => setShowVerify(true)} />
        )
      ) : (
        <>
      <Navbar
        currentRole={currentRole}
        onSelectRole={setCurrentRole}
        syncStatus={syncStatus}
        onToggleNetwork={handleToggleNetwork}
        onTriggerSync={handleTriggerSync}
        onLogout={handleLogout}
      />

      <SyncStatusBanner
        syncStatus={syncStatus}
        onRefresh={handleTriggerSync}
      />

      <main style={{ flex: 1, paddingBottom: '2rem' }}>
        {currentRole === 'trainee' && <TraineeDashboard />}
        {currentRole === 'learner' && <TraineeDashboard />}
        {currentRole === 'trainer' && <TrainerCourseBuilder />}
        {(currentRole === 'institution' || currentRole === 'institute_director') && <InstitutionSession />}
        {(currentRole === 'admin' || currentRole === 'ncct_admin') && <AdminDashboard />}
        {currentRole === 'employer' && <EmployerSearch />}
        {currentRole === 'verify' && <OfflineVerifyPage />}
        {currentRole === 'bench' && <BenchmarkPage />}
        {currentRole === 'career' && <CareerAssistant />}
        {currentRole === 'timetable' && <RoadmapPages type="timetable" />}
        {currentRole === 'hostel' && <RoadmapPages type="hostel" />}
        {currentRole === 'face' && <RoadmapPages type="face" />}
      </main>

      {/* Footer */}
      <footer style={{
        backgroundColor: 'var(--surface-color)',
        borderTop: '1px solid var(--border-color)',
        padding: '1rem',
        textAlign: 'center',
        fontSize: '0.8125rem',
        color: 'var(--text-muted)'
      }}>
        <div>
          <strong>SahakarSetu</strong> — NCCT Verifiable Offline-First Training Platform (SIH26087)
        </div>
        <div>
          Treating training as a verifiable, offline-creatable EVENT RECORD. Ed25519 Cryptographic Security.
        </div>
      </footer>
        </>
      )}
    </div>
  );
};

export const App: React.FC = () => (
  <LanguageProvider>
    <AppContent />
  </LanguageProvider>
);
