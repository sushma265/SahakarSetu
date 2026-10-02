import React, { createContext, useContext, useState, useEffect } from 'react';

export type SupportedLanguage = 'en' | 'hi';

export interface Translations {
  [key: string]: {
    en: string;
    hi: string;
  };
}

export const dictionary: Translations = {
  // Navigation & General
  app_title: { en: 'SahakarSetu', hi: 'सहकारसेतु' },
  trainee_tab: { en: 'Trainee', hi: 'शिक्षार्थी' },
  trainer_tab: { en: 'Trainer', hi: 'प्रशिक्षक' },
  hub_tab: { en: 'Hub / Inst', hi: 'हब / संस्थान' },
  admin_tab: { en: 'NCCT Admin', hi: 'एनसीसीटी व्यवस्थापक' },
  employer_tab: { en: 'Employer', hi: 'नियोक्ता' },
  verify_tab: { en: 'Offline Verify', hi: 'ऑफ़लाइन सत्यापन' },
  
  // Trainee Dashboard
  trainee_portal: { en: 'Trainee Offline Learning & Event Log Portal', hi: 'शिक्षार्थी ऑफ़लाइन शिक्षण एवं इवेंट लॉग पोर्टल' },
  trainee_welcome: { en: 'Welcome, Ramesh Kumar (RICM Chandigarh)', hi: 'स्वागत है, रमेश कुमार (आरआईसीएम चंडीगढ़)' },
  course_player: { en: 'My Course & Player', hi: 'मेरा पाठ्यक्रम और प्लेयर' },
  attendance_scan: { en: 'Attendance Scan', hi: 'उपस्थिति स्कैन' },
  assessment_quiz: { en: 'Assessment & Quiz', hi: 'मूल्यांकन और प्रश्नोत्तरी' },
  my_certificates: { en: 'My Certificates', hi: 'मेरे प्रमाणपत्र' },
  consent_privacy: { en: 'Consent & Skill Sharing', hi: 'सहमति और कौशल साझाकरण' },
  
  // Lessons & Player
  lesson_title: { en: 'Digital Financial Literacy for PACS & Rural Cooperatives', hi: 'पैक्स एवं ग्रामीण सहकारिताओं के लिए डिजिटल वित्तीय साक्षरता' },
  mark_completed: { en: 'Mark Lesson Completed', hi: 'पाठ पूरा हुआ चिन्हित करें' },
  lesson_completed_msg: { en: 'Lesson marked as completed! Signed event logged locally.', hi: 'पाठ पूरा हुआ चिन्हित किया गया! हस्ताक्षरित इवेंट स्थानीय रूप से दर्ज।' },
  
  // Attendance
  attendance_title: { en: 'Offline QR Attendance Marking', hi: 'ऑफ़लाइन क्यूआर उपस्थिति अंकन' },
  quick_scan: { en: 'Demo Quick Scan: Mark "session_morning"', hi: 'डेमो त्वरित स्कैन: "session_morning" चिन्हित करें' },
  attendance_success: { en: 'Attendance marked with Ed25519 signature!', hi: 'Ed25519 हस्ताक्षर के साथ उपस्थिति चिन्हित!' },

  // Assessment
  quiz_title: { en: 'End-Module Assessment', hi: 'मॉड्यूल-अंत मूल्यांकन' },
  submit_quiz: { en: 'Submit Assessment', hi: 'मूल्यांकन जमा करें' },
  quiz_passed: { en: 'Assessment Passed! Verified completion record generated.', hi: 'मूल्यांकन उत्तीर्ण! सत्यापित पूर्णता रिकॉर्ड तैयार।' },

  // Certificates
  cert_title: { en: 'Verifiable Programme Completion Records', hi: 'सत्यापनीय कार्यक्रम पूर्णता रिकॉर्ड' },
  issue_cert: { en: 'Request NCCT Signed Certificate', hi: 'एनसीसीटी हस्ताक्षरित प्रमाणपत्र का अनुरोध करें' },
  cert_disclaimer: { en: 'Programme completion record for training record purposes. Does not replace AICTE or Ministry-recognised diplomas.', hi: 'प्रशिक्षण रिकॉर्ड उद्देश्यों के लिए कार्यक्रम पूर्णता रिकॉर्ड। यह AICTE या मंत्रालय द्वारा मान्यता प्राप्त डिप्लोमा को प्रतिस्थापित नहीं करता है।' },
  
  // Language Switcher
  switch_lang: { en: 'Language / भाषा', hi: 'भाषा / Language' }
};

interface LanguageContextType {
  lang: SupportedLanguage;
  setLang: (l: SupportedLanguage) => void;
  t: (key: string) => string;
}

const LanguageContext = createContext<LanguageContextType>({
  lang: 'en',
  setLang: () => {},
  t: (key: string) => key
});

export const LanguageProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [lang, setLang] = useState<SupportedLanguage>(() => {
    if (typeof navigator !== 'undefined' && navigator.language && navigator.language.startsWith('hi')) {
      return 'hi';
    }
    return 'en';
  });

  const t = (key: string): string => {
    const entry = dictionary[key];
    if (!entry) return key;
    return entry[lang] || entry['en'] || key;
  };

  return (
    <LanguageContext.Provider value={{ lang, setLang, t }}>
      {children}
    </LanguageContext.Provider>
  );
};

export const useLanguage = () => useContext(LanguageContext);
