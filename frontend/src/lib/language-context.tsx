'use client';

/**
 * Global Multilingual UI Context (`LanguageProvider` & `useLanguage`).
 *
 * What: Manages the active UI & analysis language (`en` | `kn` | `hi`), persists it
 *       in `localStorage` (`lexora_lang`), updates `<html lang>`, and provides `t(key)`.
 * Why: Delivers instant switching between English, Kannada (ಕನ್ನಡ), and Hindi (हिन्दी)
 *      without losing language preference on page reload.
 * Used by: `app/layout.tsx`, `Navbar.tsx`, `Footer.tsx`, and all UI pages.
 */

import React, { createContext, useContext, useState, useEffect } from 'react';
import { Language } from './types';

interface LanguageContextType {
  language: Language;
  setLanguage: (lang: Language) => void;
  t: (key: string) => string;
}

const UI_TRANSLATIONS: Record<string, Record<Language, string>> = {
  appName: {
    en: 'LEXORA',
    kn: 'ಲೆಕ್ಸೋರಾ',
    hi: 'लेक्सोरा',
  },
  legalIntelBadge: {
    en: 'Legal Intelligence',
    kn: 'ಕಾನೂನು ಬುದ್ಧಿಮತ್ತೆ',
    hi: 'कानूनी बुद्धिमत्ता',
  },
  tagline: {
    en: 'Understand Your Rights. Understand Your Documents.',
    kn: 'ನಿಮ್ಮ ಹಕ್ಕುಗಳನ್ನು ತಿಳಿಯಿರಿ. ನಿಮ್ಮ ದಾಖಲೆಗಳನ್ನು ಅರ್ಥಮಾಡಿಕೊಳ್ಳಿ.',
    hi: 'अपने अधिकार समझें। अपने दस्तावेज़ समझें।',
  },
  navHome: {
    en: 'Home',
    kn: 'ಮುಖಪುಟ',
    hi: 'होम',
  },
  navDashboard: {
    en: 'Dashboard',
    kn: 'ಡ್ಯಾಶ್‌ಬೋರ್ಡ್',
    hi: 'डैशबोर्ड',
  },
  navUpload: {
    en: 'Upload Document',
    kn: 'ದಾಖಲೆ ಅಪ್‌ಲೋಡ್',
    hi: 'दस्तावेज़ अपलोड',
  },
  navSignIn: {
    en: 'Sign In',
    kn: 'ಸೈನ್ ಇನ್',
    hi: 'साइन इन',
  },
  navSignOut: {
    en: 'Sign Out',
    kn: 'ಸೈನ್ ಔಟ್',
    hi: 'साइन आउट',
  },
  navRiskCenter: {
    en: 'Risk Detection',
    kn: 'ಅಪಾಯ ಪತ್ತೆ',
    hi: 'जोखिम पहचान',
  },
  navMissingClauses: {
    en: 'Missing Clauses',
    kn: 'ಕಾಣೆಯಾದ ಷರತ್ತುಗಳು',
    hi: 'लापता खंड',
  },
  navAssistant: {
    en: 'AI Assistant',
    kn: 'ಎಐ ಸಹಾಯಕ',
    hi: 'एआई सहायक',
  },
  btnAnalyze: {
    en: 'Analyze Document',
    kn: 'ದಾಖಲೆ ವಿಶ್ಲೇಷಿಸಿ',
    hi: 'दस्तावेज़ का विश्लेषण करें',
  },
  btnDownloadReport: {
    en: 'Download PDF Brief',
    kn: 'PDF ವರದಿ ಡೌನ್‌ಲೋಡ್ ಮಾಡಿ',
    hi: 'PDF रिपोर्ट डाउनलोड करें',
  },
  btnExportBrief: {
    en: 'Export Brief',
    kn: 'ವರದಿ ರಫ್ತು ಮಾಡಿ',
    hi: 'रिपोर्ट डाउनलोड',
  },
  // Landing page
  heroCtaAuthed: {
    en: 'Analyze Your Document',
    kn: 'ನಿಮ್ಮ ದಾಖಲೆ ವಿಶ್ಲೇಷಿಸಿ',
    hi: 'अपना दस्तावेज़ विश्लेषित करें',
  },
  heroCtaGuest: {
    en: 'Sign In to Analyze Document',
    kn: 'ವಿಶ್ಲೇಷಿಸಲು ಸೈನ್ ಇನ್ ಮಾಡಿ',
    hi: 'विश्लेषण के लिए साइन इन करें',
  },
  heroSampleAuthed: {
    en: 'Try Sample Rental Agreement',
    kn: 'ಮಾದರಿ ಬಾಡಿಗೆ ಒಪ್ಪಂದ ಪರೀಕ್ಷಿಸಿ',
    hi: 'नमूना किराया अनुबंध आज़माएँ',
  },
  heroSampleGuest: {
    en: 'Sign In for Sample Agreement',
    kn: 'ಮಾದರಿ ಒಪ್ಪಂದಕ್ಕೆ ಸೈನ್ ಇನ್ ಮಾಡಿ',
    hi: 'नमूना अनुबंध के लिए साइन इन करें',
  },
  supportedDialects: {
    en: 'Supported Languages:',
    kn: 'ಬೆಂಬಲಿತ ಭಾಷೆಗಳು:',
    hi: 'समर्थित भाषाएँ:',
  },
  demoBadge: {
    en: 'Immediate Demonstration',
    kn: 'ತಕ್ಷಣದ ಪ್ರದರ್ಶನ',
    hi: 'त्वरित प्रदर्शन',
  },
  demoHeading: {
    en: 'Test Real-World Problematic Documents',
    kn: 'ನೈಜ ಒಪ್ಪಂದಗಳ ಅಪಾಯಗಳನ್ನು ಪರೀಕ್ಷಿಸಿ',
    hi: 'वास्तविक अनुबंधों के जोखिमों का परीक्षण करें',
  },
  demoSubtitle: {
    en: 'Explore pre-loaded authentic contracts containing harsh clauses, unfair bonds, and missing safeguards.',
    kn: 'ಕಠಿಣ ಷರತ್ತುಗಳು ಮತ್ತು ಕಾಣೆಯಾದ ರಕ್ಷಣೆಗಳನ್ನು ಹೊಂದಿರುವ ಪೂರ್ವ-ಲೋಡ್ ಮಾಡಿದ ಒಪ್ಪಂದಗಳನ್ನು ಅನ್ವೇಷಿಸಿ.',
    hi: 'कठोर शर्तों और लापता सुरक्षाओं वाले पहले से लोड किए गए अनुबंधों का अन्वेषण करें।',
  },
  viewAllDashboard: {
    en: 'View All In Dashboard',
    kn: 'ಡ್ಯಾಶ್‌ಬೋರ್ಡ್‌ನಲ್ಲಿ ಎಲ್ಲಾ ನೋಡಿ',
    hi: 'डैशबोर्ड में सभी देखें',
  },
  signInDashboard: {
    en: 'Sign In to Open Dashboard',
    kn: 'ಡ್ಯಾಶ್‌ಬೋರ್ಡ್ ತೆರೆಯಲು ಸೈನ್ ಇನ್ ಮಾಡಿ',
    hi: 'डैशबोर्ड खोलने के लिए साइन इन करें',
  },
  loadInStudio: {
    en: 'Load in Analysis Studio',
    kn: 'ವಿಶ್ಲೇಷಣಾ ಸ್ಟುಡಿಯೋದಲ್ಲಿ ತೆರೆಯಿರಿ',
    hi: 'विश्लेषण स्टूडियो में खोलें',
  },
  howItWorksTitle: {
    en: 'How LEXORA Protects Ordinary Citizens',
    kn: 'ಲೆಕ್ಸೋರಾ ಸಾಮಾನ್ಯ ನಾಗರಿಕರನ್ನು ಹೇಗೆ ರಕ್ಷಿಸುತ್ತದೆ',
    hi: 'लेक्सोरा आम नागरिकों की सुरक्षा कैसे करता है',
  },
  step1Title: {
    en: 'Ingest & Extract',
    kn: 'ದಾಖಲೆ ಓದಿ ಮತ್ತು ವಿಂಗಡಿಸಿ',
    hi: 'दस्तावेज़ पढ़ें और निकालें',
  },
  step2Title: {
    en: 'Audit & Diagnose',
    kn: 'ಅಪಾಯ ಮತ್ತು ಕೊರತೆ ಪರಿಶೀಲಿಸಿ',
    hi: 'जोखिम और कमी की जाँच करें',
  },
  step3Title: {
    en: 'Interactive Studio',
    kn: 'ಸಂವಾದಾತ್ಮಕ ಸ್ಟುಡಿಯೋ',
    hi: 'इंटरैक्टिव स्टूडियो',
  },
  privacyTitle: {
    en: 'Citizen Privacy & Ethical Safeguards',
    kn: 'ನಾಗರಿಕ ಗೌಪ್ಯತೆ ಮತ್ತು ನೈತಿಕ ರಕ್ಷಣೆ',
    hi: 'नागरिक गोपनीयता और नैतिक सुरक्षा',
  },
  getStartedNow: {
    en: 'Get Started Now',
    kn: 'ಈಗಲೇ ಪ್ರಾರಂಭಿಸಿ',
    hi: 'अभी शुरू करें',
  },
  signInGetStarted: {
    en: 'Sign In to Get Started',
    kn: 'ಪ್ರಾರಂಭಿಸಲು ಸೈನ್ ಇನ್ ಮಾಡಿ',
    hi: 'शुरू करने के लिए साइन इन करें',
  },
  // Auth page
  authSignInTitle: {
    en: 'Sign In to LEXORA',
    kn: 'ಲೆಕ್ಸೋರಾಗೆ ಸೈನ್ ಇನ್ ಮಾಡಿ',
    hi: 'लेक्सोरा में साइन इन करें',
  },
  authRegisterTitle: {
    en: 'Create Citizen Account',
    kn: 'ನಾಗರಿಕ ಖಾತೆ ರಚಿಸಿ',
    hi: 'नागरिक खाता बनाएँ',
  },
  authDemoOption: {
    en: 'Option 1 • Instant Evaluation',
    kn: 'ಆಯ್ಕೆ 1 • ತಕ್ಷಣದ ಮೌಲ್ಯಮಾಪನ',
    hi: 'विकल्प 1 • त्वरित मूल्यांकन',
  },
  authDemoBtn: {
    en: 'Demo Account',
    kn: 'ಡೆಮೊ ಖಾತೆ',
    hi: 'डेमो खाता',
  },
  authSignInOption: {
    en: 'Option 2 • Sign In Account',
    kn: 'ಆಯ್ಕೆ 2 • ಖಾತೆಗೆ ಸೈನ್ ಇನ್',
    hi: 'विकल्प 2 • खाते में साइन इन',
  },
  authRegisterOption: {
    en: 'Option 2 • Register New Account',
    kn: 'ಆಯ್ಕೆ 2 • ಹೊಸ ಖಾತೆ ನೋಂದಣಿ',
    hi: 'विकल्प 2 • नया खाता पंजीकृत करें',
  },
  authSignInBtn: {
    en: 'Sign In Account',
    kn: 'ಸೈನ್ ಇನ್ ಮಾಡಿ',
    hi: 'साइन इन करें',
  },
  authCreateBtn: {
    en: 'Create Account',
    kn: 'ಖಾತೆ ರಚಿಸಿ',
    hi: 'खाता बनाएँ',
  },
  // Dashboard
  dashEyebrow: {
    en: 'Citizen Intelligence Center',
    kn: 'ನಾಗರಿಕ ಕಾನೂನು ಕೇಂದ್ರ',
    hi: 'नागरिक कानूनी केंद्र',
  },
  dashWelcome: {
    en: 'Welcome',
    kn: 'ಸ್ವಾಗತ',
    hi: 'स्वागत है',
  },
  dashSubtitle: {
    en: 'Review your legal documents, track identified contractual risks, and access multilingual AI studio guidance.',
    kn: 'ನಿಮ್ಮ ಕಾನೂನು ದಾಖಲೆಗಳನ್ನು ಪರಿಶೀಲಿಸಿ, ಒಪ್ಪಂದದ ಅಪಾಯಗಳನ್ನು ಗುರುತಿಸಿ ಮತ್ತು ಬಹುಭಾಷಾ ಎಐ ಮಾರ್ಗದರ್ಶನ ಪಡೆಯಿರಿ.',
    hi: 'अपने कानूनी दस्तावेज़ों की समीक्षा करें, अनुबंध जोखिमों को ट्रैक करें और बहुभाषी एआई मार्गदर्शन प्राप्त करें।',
  },
  dashUploadNew: {
    en: 'Upload New Document',
    kn: 'ಹೊಸ ದಾಖಲೆ ಅಪ್‌ಲೋಡ್ ಮಾಡಿ',
    hi: 'नया दस्तावेज़ अपलोड करें',
  },
  dashTotalDocs: {
    en: 'Total Documents',
    kn: 'ಒಟ್ಟು ದಾಖಲೆಗಳು',
    hi: 'कुल दस्तावेज़',
  },
  dashAnalyzed: {
    en: 'Analyzed & Verified',
    kn: 'ವಿಶ್ಲೇಷಿಸಿದ ದಾಖಲೆಗಳು',
    hi: 'विश्लेषित और सत्यापित',
  },
  dashRecentDocs: {
    en: 'Recent Legal Documents',
    kn: 'ಇತ್ತೀಚಿನ ಕಾನೂನು ದಾಖಲೆಗಳು',
    hi: 'हालिया कानूनी दस्तावेज़',
  },
  dashSearchPlaceholder: {
    en: 'Search documents or categories...',
    kn: 'ದಾಖಲೆಗಳು ಅಥವಾ ವರ್ಗಗಳನ್ನು ಹುಡುಕಿ...',
    hi: 'दस्तावेज़ या श्रेणी खोजें...',
  },
  // Upload page
  uploadTitle: {
    en: 'Upload Citizen Legal Document',
    kn: 'ಕಾನೂನು ದಾಖಲೆ ಅಪ್‌ಲೋಡ್ ಮಾಡಿ',
    hi: 'कानूनी दस्तावेज़ अपलोड करें',
  },
  uploadSubtitle: {
    en: 'Submit any contract, lease, bond, or legal notice to receive plain-language simplification, risk auditing, and missing clause diagnosis.',
    kn: 'ಸರಳ ಭಾಷಾ ವಿವರಣೆ, ಅಪಾಯ ಪರಿಶೀಲನೆ ಮತ್ತು ಕಾಣೆಯಾದ ಷರತ್ತುಗಳ ಪತ್ತೆಗಾಗಿ ಯಾವುದೇ ಒಪ್ಪಂದವನ್ನು ಅಪ್‌ಲೋಡ್ ಮಾಡಿ.',
    hi: 'सरल भाषा स्पष्टीकरण, जोखिम ऑडिट और लापता खंड की जाँच के लिए कोई भी अनुबंध या कानूनी नोटिस अपलोड करें।',
  },
  uploadDropPrompt: {
    en: 'Drag and drop your legal document here',
    kn: 'ನಿಮ್ಮ ಕಾನೂನು ದಾಖಲೆಯನ್ನು ಇಲ್ಲಿ ಎಳೆದು ಬಿಡಿ',
    hi: 'अपना कानूनी दस्तावेज़ यहाँ खींचें और छोड़ें',
  },
  uploadProceed: {
    en: 'Proceed to Document Studio',
    kn: 'ಡಾಕ್ಯುಮೆಂಟ್ ಸ್ಟುಡಿಯೋಗೆ ಮುಂದುವರಿಯಿರಿ',
    hi: 'दस्तावेज़ स्टूडियो पर जाएँ',
  },
  // Studio tabs & actions
  tabOverview: {
    en: 'Overview',
    kn: 'ಸಾರಾಂಶ',
    hi: 'सारांश',
  },
  tabObligations: {
    en: 'Obligations',
    kn: 'ಬಾಧ್ಯತೆಗಳು',
    hi: 'दायित्व',
  },
  tabRisks: {
    en: 'Risks',
    kn: 'ಅಪಾಯಗಳು',
    hi: 'जोखिम',
  },
  tabMissing: {
    en: 'Missing',
    kn: 'ಕಾಣೆಯಾದವು',
    hi: 'लापता खंड',
  },
  tabUnclear: {
    en: 'Confusing Legalese',
    kn: 'ಗೊಂದಲಮಯ ಪದಗಳು',
    hi: 'अस्पष्ट शब्दावली',
  },
  tabChat: {
    en: 'AI Guidance',
    kn: 'ಎಐ ಮಾರ್ಗದರ್ಶನ',
    hi: 'एआई मार्गदर्शन',
  },
  plainLanguageTitle: {
    en: 'Plain-Language Explanation',
    kn: 'ಸರಳ ಭಾಷಾ ವಿವರಣೆ',
    hi: 'सरल भाषा में व्याख्या',
  },
  reAnalyze: {
    en: 'Re-Analyze',
    kn: 'ಮರು-ವಿಶ್ಲೇಷಿಸಿ',
    hi: 'पुनः विश्लेषण',
  },
  viewPassage: {
    en: 'View Passage',
    kn: 'ಭಾಗವನ್ನು ನೋಡಿ',
    hi: 'अनुच्छेद देखें',
  },
  originalPassageHeader: {
    en: 'Original Contract Passage',
    kn: 'ಮೂಲ ಒಪ್ಪಂದದ ಪಠ್ಯ',
    hi: 'मूल अनुबंध पाठ',
  },
  riskCenterTitle: {
    en: 'Risk Detection Center',
    kn: 'ಅಪಾಯ ಪತ್ತೆ ಕೇಂದ್ರ',
    hi: 'जोखिम पहचान केंद्र',
  },
  missingClausesTitle: {
    en: 'Missing-Clause Diagnostic',
    kn: 'ಕಾಣೆಯಾದ ಷರತ್ತುಗಳ ಪರಿಶೀಲನೆ',
    hi: 'लापता खंड निदान',
  },
  reportTitle: {
    en: 'Executive Contract Analysis',
    kn: 'ಕಾರ್ಯನಿರ್ವಾಹಕ ಒಪ್ಪಂದ ವಿಶ್ಲೇಷಣೆ',
    hi: 'कार्यकारी अनुबंध विश्लेषण',
  },
  backToStudio: {
    en: 'Back to Split-Screen Studio',
    kn: 'ಸ್ಟುಡಿಯೋಗೆ ಹಿಂತಿರುಗಿ',
    hi: 'स्टूडियो पर वापस जाएँ',
  },
  disclaimer: {
    en: 'Educational citizen information only. Not formal legal advice.',
    kn: 'ಶೈಕ್ಷಣಿಕ ನಾಗರಿಕ ಮಾಹಿತಿಗಾಗಿ ಮಾತ್ರ. ಅಧಿಕೃತ ಕಾನೂನು ಸಲಹೆಯಲ್ಲ.',
    hi: 'केवल शैक्षिक नागरिक सूचना के लिए। औपचारिक कानूनी सलाह नहीं।',
  },
};

const LanguageContext = createContext<LanguageContextType | undefined>(undefined);

export function LanguageProvider({ children }: { children: React.ReactNode }) {
  const [language, setLanguageState] = useState<Language>('en');

  useEffect(() => {
    if (typeof window !== 'undefined') {
      const saved = localStorage.getItem('lexora_lang');
      if (saved === 'en' || saved === 'kn' || saved === 'hi') {
        setLanguageState(saved);
        document.documentElement.lang = saved;
      }
    }
  }, []);

  const setLanguage = (lang: Language) => {
    setLanguageState(lang);
    if (typeof window !== 'undefined') {
      localStorage.setItem('lexora_lang', lang);
      document.documentElement.lang = lang;
    }
  };

  const t = (key: string): string => {
    return UI_TRANSLATIONS[key]?.[language] || UI_TRANSLATIONS[key]?.['en'] || key;
  };

  return (
    <LanguageContext.Provider value={{ language, setLanguage, t }}>
      {children}
    </LanguageContext.Provider>
  );
}

export function useLanguage() {
  const context = useContext(LanguageContext);
  if (!context) throw new Error('useLanguage must be used within a LanguageProvider');
  return context;
}
