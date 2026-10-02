import React, { useState, useEffect } from 'react';
import { BookOpen, CheckCircle, Award, QrCode, Download, Globe, Shield, RefreshCw, Eye } from 'lucide-react';
import { localEngine } from '../services/localEngine';
import { db, CourseRecord } from '../db/database';
import { EventType, Projections } from '@protocol/events';
import { OfflineVideoPlayer } from '../components/OfflineVideoPlayer';
import { QRCertificate } from '../components/QRCertificate';

export const TraineeDashboard: React.FC = () => {
  const [projections, setProjections] = useState<Projections | null>(null);
  const [activeTab, setActiveTab] = useState<'courses' | 'quiz' | 'attendance' | 'certs' | 'passport'>('courses');
  const [selectedCourse, setSelectedCourse] = useState<CourseRecord | null>(null);
  const [lang, setLang] = useState<'en' | 'hi'>('en');
  const [currentLessonIdx, setCurrentLessonIdx] = useState(0);

  // Quiz state
  const [quizAnswers, setQuizAnswers] = useState<Record<string, number>>({});
  const [quizSubmitted, setQuizSubmitted] = useState(false);
  const [quizScore, setQuizScore] = useState<number | null>(null);

  // Attendance state
  const [sessionInput, setSessionInput] = useState('');
  const [attendanceMsg, setAttendanceMsg] = useState<string | null>(null);

  // Skill passport consent
  const [consentGiven, setConsentGiven] = useState(true);

  // Current learner: Ramesh Kumar (learner_1)
  const learnerId = localStorage.getItem("sahakar_userId") || 'learner_1';
  const learnerName = localStorage.getItem("sahakar_username") || 'Ramesh Kumar';
  const programmeId = 'prog_ncct_01';

  useEffect(() => {
    loadData();
  }, []);

  const loadData = async () => {
    const proj = await localEngine.getProjections();
    setProjections(proj);
    const course = await db.courses.get('course_dfl');
    if (course) setSelectedCourse(course);
  };

  const handleCompleteLesson = async (lessonId: string) => {
    await localEngine.createAndIngestEvent(learnerId, programmeId, EventType.LESSON_COMPLETED, {
      course_id: selectedCourse?.course_id || 'course_dfl',
      lesson_id: lessonId
    });
    await loadData();
  };

  const handleQuizSubmit = async () => {
    if (!selectedCourse?.quiz) return;
    const questions = selectedCourse.quiz.questions;
    let score = 0;
    questions.forEach((q) => {
      if (quizAnswers[q.id] === q.correct_index) {
        score += 1;
      }
    });

    const percentage = (score / questions.length) * 100;
    const passed = percentage >= 60.0;
    setQuizScore(score);
    setQuizSubmitted(true);

    // Record quiz attempt event
    await localEngine.createAndIngestEvent(learnerId, programmeId, EventType.QUIZ_ATTEMPT, {
      quiz_id: selectedCourse.quiz.quiz_id,
      score: score,
      total: questions.length,
      percentage: percentage,
      passed: passed
    });

    // Check if course fully completed -> Issue certificate event automatically
    const proj = await localEngine.getProjections();
    const progressKey = `${learnerId}:${selectedCourse.course_id}`;
    const completedCount = proj.course_progress[progressKey]?.count || 0;

    if (completedCount >= selectedCourse.lessons.length && passed) {
      // Issue cert request
      const compactPayload = {
        v: 1,
        learner_id: learnerId,
        course_id: selectedCourse.course_id,
        issued_at: new Date().toISOString(),
        issuer_id: 'NCCT_RPI_HUB_01',
        sig: 'mock_cert_sig_' + Math.random().toString(36).substring(2)
      };
      await localEngine.createAndIngestEvent(learnerId, programmeId, EventType.CERT_REQUESTED, {
        certificate_id: 'cert_' + Math.random().toString(36).substring(2, 10),
        course_id: selectedCourse.course_id,
        issued_at: new Date().toISOString(),
        issuer_id: 'NCCT_RPI_HUB_01',
        qr_payload: JSON.stringify(compactPayload)
      });
    }

    await loadData();
  };

  const handleMarkAttendance = async (code: string) => {
    if (!code) return;
    await localEngine.createAndIngestEvent(learnerId, programmeId, EventType.ATTENDANCE_MARKED, {
      session_id: code.trim(),
      status: 'PRESENT'
    });
    setAttendanceMsg(`Attendance marked successfully for Session "${code}"! Event signed on-device.`);
    setSessionInput('');
    await loadData();
  };

  const currentLearner = projections?.learners[learnerId] || { name: learnerName, institution_id: 'RICM Chandigarh' };
  const progressKey = `${learnerId}:${selectedCourse?.course_id || 'course_dfl'}`;
  const completedLessons = projections?.course_progress[progressKey]?.completed_lessons || [];
  const progressPct = Math.round((completedLessons.length / (selectedCourse?.lessons.length || 3)) * 100);

  const quizResult = projections?.quiz_results[`${learnerId}:quiz_dfl_01`];
  const certs = projections?.certificates ? Object.values(projections.certificates).filter(c => c.learner_id === learnerId) : [];

  return (
    <div style={{ maxWidth: '1000px', margin: '1.5rem auto', padding: '0 1rem' }}>
      {/* Learner Profile Banner */}
      <div className="card" style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', flexWrap: 'wrap', gap: '1rem' }}>
        <div>
          <span className="badge badge-info" style={{ marginBottom: '0.25rem' }}>Learner Profile</span>
          <h2 style={{ fontSize: '1.5rem', fontWeight: 800 }}>{currentLearner.name}</h2>
          <p style={{ fontSize: '0.875rem', color: 'var(--text-muted)' }}>
            Institution: <strong>{currentLearner.institution_id}</strong> | ID: <code>{learnerId}</code>
          </p>
        </div>

        {/* Progress Ring */}
        <div style={{ display: 'flex', alignItems: 'center', gap: '1rem' }}>
          <div style={{ position: 'relative', width: '64px', height: '64px' }}>
            <svg width="64" height="64" viewBox="0 0 36 36">
              <path stroke="#E2E8F0" strokeWidth="3.8" fill="none" d="M18 2.0845 a 15.9155 15.9155 0 0 1 0 31.831 a 15.9155 15.9155 0 0 1 0 -31.831" />
              <path stroke="var(--primary-color)" strokeDasharray={`${progressPct}, 100`} strokeWidth="3.8" strokeLinecap="round" fill="none" d="M18 2.0845 a 15.9155 15.9155 0 0 1 0 31.831 a 15.9155 15.9155 0 0 1 0 -31.831" />
            </svg>
            <div style={{ position: 'absolute', inset: 0, display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: '0.875rem', fontWeight: 800 }}>
              {progressPct}%
            </div>
          </div>
          <div>
            <div style={{ fontSize: '0.875rem', fontWeight: 700 }}>Course Progress</div>
            <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>{completedLessons.length} of {selectedCourse?.lessons.length || 3} lessons</div>
          </div>
        </div>
      </div>

      {/* Trainee Sub-Tabs */}
      <div style={{ display: 'flex', gap: '0.5rem', marginBottom: '1.5rem', borderBottom: '2px solid var(--border-color)', paddingBottom: '0.5rem', overflowX: 'auto' }}>
        <button className={activeTab === 'courses' ? 'btn-primary' : 'btn-secondary'} onClick={() => setActiveTab('courses')}>
          <BookOpen size={16} style={{ marginRight: '6px' }} /> My Course & Player
        </button>
        <button className={activeTab === 'quiz' ? 'btn-primary' : 'btn-secondary'} onClick={() => setActiveTab('quiz')}>
          <Award size={16} style={{ marginRight: '6px' }} /> Quiz & Assessment
        </button>
        <button className={activeTab === 'attendance' ? 'btn-primary' : 'btn-secondary'} onClick={() => setActiveTab('attendance')}>
          <QrCode size={16} style={{ marginRight: '6px' }} /> Attendance Scan
        </button>
        <button className={activeTab === 'certs' ? 'btn-primary' : 'btn-secondary'} onClick={() => setActiveTab('certs')}>
          <CheckCircle size={16} style={{ marginRight: '6px' }} /> Certificates ({certs.length})
        </button>
        <button className={activeTab === 'passport' ? 'btn-primary' : 'btn-secondary'} onClick={() => setActiveTab('passport')}>
          <Shield size={16} style={{ marginRight: '6px' }} /> Skill Passport
        </button>
      </div>

      {/* Tab 1: Course Player */}
      {activeTab === 'courses' && selectedCourse && (
        <div>
          {/* Header Controls */}
          <div className="card" style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', flexWrap: 'wrap', gap: '1rem' }}>
            <div>
              <h3 style={{ fontSize: '1.25rem', fontWeight: 700 }}>
                {lang === 'hi' ? selectedCourse.title_hi : selectedCourse.title_en}
              </h3>
              <p style={{ fontSize: '0.875rem', color: 'var(--text-muted)' }}>
                {lang === 'hi' ? selectedCourse.description_hi : selectedCourse.description_en}
              </p>
            </div>

            <div style={{ display: 'flex', gap: '0.5rem' }}>
              <button
                className="btn-secondary"
                onClick={() => setLang(lang === 'en' ? 'hi' : 'en')}
                style={{ height: '40px' }}
              >
                <Globe size={16} style={{ marginRight: '6px' }} /> Language: {lang === 'en' ? 'English (EN)' : 'हिंदी (HI)'}
              </button>
              <button className="btn-secondary" style={{ height: '40px' }} title="Available offline in IndexedDB">
                <Download size={16} style={{ marginRight: '6px' }} /> Downloaded Offline
              </button>
            </div>
          </div>

          {/* Lesson Player View */}
          <div className="card">
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1rem', flexWrap: 'wrap', gap: '0.5rem' }}>
              <h4 style={{ fontSize: '1.125rem', fontWeight: 700, color: 'var(--primary-color)' }}>
                Lesson {currentLessonIdx + 1}: {lang === 'hi' ? selectedCourse.lessons[currentLessonIdx].title_hi : selectedCourse.lessons[currentLessonIdx].title_en}
              </h4>
              {completedLessons.includes(selectedCourse.lessons[currentLessonIdx].lesson_id) ? (
                <span className="badge badge-success">Completed & Signed</span>
              ) : (
                <button
                  className="btn-primary"
                  onClick={() => handleCompleteLesson(selectedCourse.lessons[currentLessonIdx].lesson_id)}
                >
                  Mark Lesson Completed
                </button>
              )}
            </div>

            {/* Real Offline Video / PDF Content Player */}
            <OfflineVideoPlayer
              lessonTitle={lang === 'hi' ? selectedCourse.lessons[currentLessonIdx].title_hi : selectedCourse.lessons[currentLessonIdx].title_en}
              lessonContent={lang === 'hi' ? selectedCourse.lessons[currentLessonIdx].content_hi : selectedCourse.lessons[currentLessonIdx].content_en}
              courseId={selectedCourse.course_id}
              lessonId={selectedCourse.lessons[currentLessonIdx].lesson_id}
            />

            {/* Lesson Navigation Buttons */}
            <div style={{ display: 'flex', justifyContent: 'space-between', gap: '1rem' }}>
              <button
                className="btn-secondary"
                disabled={currentLessonIdx === 0}
                onClick={() => setCurrentLessonIdx(i => i - 1)}
              >
                Previous Lesson
              </button>
              <button
                className="btn-secondary"
                disabled={currentLessonIdx === selectedCourse.lessons.length - 1}
                onClick={() => setCurrentLessonIdx(i => i + 1)}
              >
                Next Lesson
              </button>
            </div>
          </div>
        </div>
      )}

      {/* Tab 2: Quiz & Assessment */}
      {activeTab === 'quiz' && selectedCourse?.quiz && (
        <div className="card">
          <h3 style={{ fontSize: '1.25rem', fontWeight: 700, marginBottom: '0.5rem' }}>
            {selectedCourse.quiz.title} (Passing Threshold: 60%)
          </h3>

          {quizResult && (
            <div style={{
              padding: '1rem', borderRadius: '8px', marginBottom: '1.5rem',
              backgroundColor: quizResult.passed ? 'var(--success-light)' : 'var(--accent-light)',
              color: quizResult.passed ? 'var(--success-color)' : 'var(--accent-color)'
            }}>
              <strong>Previous Attempts: {quizResult.attempts_count}</strong> | Best Score: {quizResult.best_score} / {selectedCourse.quiz.questions.length} ({quizResult.best_percentage}%) - {quizResult.passed ? 'PASSED ✅' : 'FAILED'}
            </div>
          )}

          {selectedCourse.quiz.questions.map((q, idx) => (
            <div key={q.id} style={{ marginBottom: '1.5rem', paddingBottom: '1rem', borderBottom: '1px solid var(--border-color)' }}>
              <p style={{ fontWeight: 700, marginBottom: '0.75rem' }}>
                Q{idx + 1}. {lang === 'hi' ? q.question_hi : q.question_en}
              </p>
              <div style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem' }}>
                {(lang === 'hi' ? q.options_hi : q.options_en).map((opt, optIdx) => (
                  <label
                    key={optIdx}
                    style={{
                      display: 'flex',
                      alignItems: 'center',
                      gap: '0.5rem',
                      padding: '0.75rem',
                      borderRadius: '8px',
                      border: '1px solid var(--border-color)',
                      cursor: 'pointer',
                      backgroundColor: quizAnswers[q.id] === optIdx ? 'var(--primary-light)' : 'var(--surface-color)'
                    }}
                  >
                    <input
                      type="radio"
                      name={`quiz_${q.id}`}
                      checked={quizAnswers[q.id] === optIdx}
                      onChange={() => setQuizAnswers({ ...quizAnswers, [q.id]: optIdx })}
                    />
                    <span>{opt}</span>
                  </label>
                ))}
              </div>
            </div>
          ))}

          <button className="btn-primary" onClick={handleQuizSubmit} style={{ width: '100%', marginTop: '1rem' }}>
            Submit Quiz & Sign Result Event
          </button>
        </div>
      )}

      {/* Tab 3: Attendance Scan */}
      {activeTab === 'attendance' && (
        <div className="card">
          <h3 style={{ fontSize: '1.25rem', fontWeight: 700, marginBottom: '0.5rem' }}>
            Session QR Attendance Scan / Fallback Code (Demo)
          </h3>
          <p style={{ fontSize: '0.875rem', color: 'var(--text-muted)', marginBottom: '1rem' }}>
            Scan the rotating QR code displayed on the institution hub screen, or enter the session code manually below.
          </p>

          <div style={{ display: 'flex', gap: '0.5rem', marginBottom: '1rem' }}>
            <input
              type="text"
              placeholder="Enter Session Code (e.g. session_morning)"
              value={sessionInput}
              onChange={e => setSessionInput(e.target.value)}
              style={{ flex: 1, padding: '0.75rem', borderRadius: '8px', border: '1px solid var(--border-color)' }}
            />
            <button className="btn-primary" onClick={() => handleMarkAttendance(sessionInput)}>
              Mark Attendance
            </button>
          </div>

          <button
            className="btn-secondary"
            onClick={() => handleMarkAttendance('session_morning')}
            style={{ width: '100%' }}
          >
            <QrCode size={18} style={{ marginRight: '6px' }} /> Demo Quick Scan: Mark "session_morning"
          </button>

          {attendanceMsg && (
            <div style={{ marginTop: '1rem', padding: '0.75rem', borderRadius: '8px', backgroundColor: 'var(--success-light)', color: 'var(--success-color)' }}>
              {attendanceMsg}
            </div>
          )}
        </div>
      )}

      {/* Tab 4: Certificates */}
      {activeTab === 'certs' && (
        <div>
          {certs.length === 0 ? (
            <div className="card" style={{ textAlign: 'center', padding: '3rem 1rem' }}>
              <Award size={48} color="var(--text-muted)" style={{ marginBottom: '1rem' }} />
              <h3>No Certificate Issued Yet</h3>
              <p style={{ color: 'var(--text-muted)' }}>Complete all 3 lessons and score &gt;= 60% on the quiz to automatically earn your verifiable Ed25519 certificate!</p>
            </div>
          ) : (
            certs.map(cert => (
              <QRCertificate
                key={cert.certificate_id}
                learnerName={currentLearner.name}
                courseTitle={selectedCourse?.title_en || 'Digital Financial Literacy for PACS'}
                issuedAt={cert.issued_at || new Date().toISOString()}
                qrPayload={cert.qr_payload || cert.certificate_id}
                ncctPubKey="9cf27170fa4d173d1f3b0631efb702ec947dfedfbfa2efd9dd9be117565d70f0"
              />
            ))
          )}
        </div>
      )}

      {/* Tab 5: Skill Passport */}
      {activeTab === 'passport' && (
        <div className="card">
          <h3 style={{ fontSize: '1.25rem', fontWeight: 700, marginBottom: '0.5rem' }}>
            Skill Passport & Consent Preferences
          </h3>
          <p style={{ fontSize: '0.875rem', color: 'var(--text-muted)', marginBottom: '1rem' }}>
            Control visibility of your verified NCCT training credentials and skills for cooperative employers.
          </p>

          <div style={{ padding: '1rem', borderRadius: '8px', border: '1px solid var(--border-color)', marginBottom: '1rem' }}>
            <label style={{ display: 'flex', alignItems: 'center', gap: '0.75rem', cursor: 'pointer', fontWeight: 700 }}>
              <input
                type="checkbox"
                checked={consentGiven}
                onChange={e => setConsentGiven(e.target.checked)}
                style={{ width: '20px', height: '20px' }}
              />
              Share my verified training claims with potential cooperative employers
            </label>
          </div>

          <div style={{ backgroundColor: 'var(--bg-color)', padding: '1rem', borderRadius: '8px' }}>
            <h4 style={{ fontSize: '1rem', fontWeight: 700, marginBottom: '0.5rem' }}>Verified Skills Badge List:</h4>
            {certs.length > 0 ? (
              <div style={{ display: 'flex', gap: '0.5rem', flexWrap: 'wrap' }}>
                <span className="badge badge-success">Digital Financial Literacy</span>
                <span className="badge badge-success">PACS Accounting</span>
                <span className="badge badge-success">UPI Cashbook Management</span>
              </div>
            ) : (
              <p style={{ fontSize: '0.875rem', color: 'var(--text-muted)', margin: 0 }}>No skills verified yet. Complete a course to earn skills.</p>
            )}
          </div>
        </div>
      )}
    </div>
  );
};
