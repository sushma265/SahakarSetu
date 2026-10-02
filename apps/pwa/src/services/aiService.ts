export interface GeneratedCourseDraft {
  title_en: string;
  title_hi: string;
  summary_en: string;
  summary_hi: string;
  lessons: Array<{
    lesson_id: string;
    title_en: string;
    title_hi: string;
    content_en: string;
    content_hi: string;
  }>;
  mcqs: Array<{
    id: string;
    question_en: string;
    question_hi: string;
    options_en: string[];
    options_hi: string[];
    correct_index: number;
  }>;
  confidence_score: number;
  provider: string;
}

export interface AIProvider {
  name: string;
  generateDraft(rawContent: string): Promise<GeneratedCourseDraft>;
}

export class MockAIProvider implements AIProvider {
  name = 'NCCT Local Edge AI (Offline Mock)';

  async generateDraft(rawContent: string): Promise<GeneratedCourseDraft> {
    // Simulate generation latency
    await new Promise(resolve => setTimeout(resolve, 800));

    const topic = rawContent.slice(0, 40).trim() || 'Cooperative Credit Governance & Digital Literacy';

    return {
      title_en: `${topic} - Training Pack`,
      title_hi: `${topic} - प्रशिक्षण मॉड्यूल`,
      summary_en: `Summary: Key principles of ${topic}, including ledger management, PACS compliance, digital UPI payments, and governance rules specified by Ministry of Cooperation.`,
      summary_hi: `सारांश: ${topic} के प्रमुख सिद्धांत, जिसमें बही-खाता प्रबंधन, पैक्स (PACS) अनुपालन, डिजिटल यूपीआई भुगतान और सहकारिता मंत्रालय के नियम शामिल हैं।`,
      lessons: [
        {
          lesson_id: 'lesson_ai_1',
          title_en: '1. Introduction to Digital Cooperative Operations',
          title_hi: '1. डिजिटल सहकारी संचालन का परिचय',
          content_en: 'Cooperative societies must adopt modern digital accounting, transparent records, and offline-first verifiable credentials to protect member assets.',
          content_hi: 'सदस्य परिसंपत्तियों की सुरक्षा के लिए सहकारी समितियों को आधुनिक डिजिटल लेखांकन, पारदर्शी रिकॉर्ड और ऑफलाइन-फ़र्स्ट सत्यापनीय क्रेडेंशियल अपनाने चाहिए।'
        },
        {
          lesson_id: 'lesson_ai_2',
          title_en: '2. PACS Digital Financial Management & Ledger Verification',
          title_hi: '2. पैक्स डिजिटल वित्तीय प्रबंधन एवं खाता सत्यापन',
          content_en: 'Primary Agricultural Credit Societies (PACS) should conduct daily cashbook reconciliation and record signed offline audit events.',
          content_hi: 'प्राथमिक कृषि ऋण समितियों (PACS) को दैनिक रोकड़ बही का मिलान करना चाहिए और हस्ताक्षरित ऑफ़लाइन ऑडिट इवेंट रिकॉर्ड करने चाहिए।'
        }
      ],
      mcqs: [
        {
          id: 'mcq_1',
          question_en: 'What is the primary benefit of offline-first signed event records for PACS?',
          question_hi: 'पैक्स (PACS) के लिए ऑफ़लाइन-फ़र्स्ट हस्ताक्षरित इवेंट रिकॉर्ड का मुख्य लाभ क्या है?',
          options_en: ['No internet needed at village hubs', 'Requires continuous 5G', 'Deletes old records', 'Manual paper logs'],
          options_hi: ['ग्रामीण केंद्रों पर इंटरनेट की आवश्यकता नहीं', 'सतत 5G आवश्यकता', 'पुराने रिकॉर्ड हटाता है', 'मैन्युअल कागजी लॉग'],
          correct_index: 0
        },
        {
          id: 'mcq_2',
          question_en: 'How are attendance conflicts resolved under the SahakarSetu protocol?',
          question_hi: 'सहकारसेतु प्रोटोकॉल के तहत उपस्थिति विवादों को कैसे हल किया जाता है?',
          options_en: ['Earliest HLC timestamp preserved & flagged for review', 'Random selection', 'Latest phone overwrites', 'Delete session'],
          options_hi: ['प्रारंभिक HLC टाइमस्टैम्प सुरक्षित और समीक्षा के लिए ध्वजंकित', 'यादृच्छिक चयन', 'नवीनतम फोन ओवरराइट', 'सत्र हटाएं'],
          correct_index: 0
        },
        {
          id: 'mcq_3',
          question_en: 'Which cryptographic algorithm signs SahakarSetu certificates?',
          question_hi: 'सहकारसेतु प्रमाणपत्रों पर कौन सा क्रिप्टोग्राफिक एल्गोरिदम हस्ताक्षर करता है?',
          options_en: ['Ed25519', 'MD5', 'Plain text', 'DES'],
          options_hi: ['Ed25519', 'MD5', 'सादा पाठ', 'DES'],
          correct_index: 0
        },
        {
          id: 'mcq_4',
          question_en: 'What information is included in the verifiable QR payload?',
          question_hi: 'सत्यापनीय क्यूआर पेलोड में कौन सी जानकारी शामिल है?',
          options_en: ['Compact learner ID, course ID & signature (NO PII)', 'Full Aadhaar & Phone Number', 'Bank password', 'Biometric raw images'],
          options_hi: ['संक्षिप्त शिक्षार्थी आईडी, पाठ्यक्रम आईडी और हस्ताक्षर (कोई PII नहीं)', 'पूरा आधार और फोन नंबर', 'बैंक पासवर्ड', 'बायोमेट्रिक रॉ इमेज'],
          correct_index: 0
        },
        {
          id: 'mcq_5',
          question_en: 'What is the small-group suppression default threshold k for NCCT Admin reports?',
          question_hi: 'एनसीसीटी व्यवस्थापक रिपोर्ट के लिए लघु-समूह दमन डिफ़ॉल्ट सीमा k क्या है?',
          options_en: ['k = 5', 'k = 100', 'k = 0', 'k = 1'],
          options_hi: ['k = 5', 'k = 100', 'k = 0', 'k = 1'],
          correct_index: 0
        }
      ],
      confidence_score: 0.94,
      provider: this.name
    };
  }
}

export class ExternalLLMProviderAdapter implements AIProvider {
  name = 'External LLM API (OpenAI/Anthropic Adapter Stub)';
  async generateDraft(rawContent: string): Promise<GeneratedCourseDraft> {
    // Adapter stub that calls external endpoint if configured
    return new MockAIProvider().generateDraft(rawContent);
  }
}

export class BhashiniTranslationAdapter {
  name = 'Bhashini Indian Language API (22 Languages Adapter Stub)';
  async translateText(text: string, targetLang: string): Promise<string> {
    // Mock translation stub for Bhashini
    return `[${targetLang.toUpperCase()} Bhashini Translated]: ${text}`;
  }
}
