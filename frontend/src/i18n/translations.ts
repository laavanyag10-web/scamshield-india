export type Language = 'en' | 'hi';

export interface TranslationDict {
  appName: string;
  tagline: string;
  navChecker: string;
  navScamGuide: string;
  darkMode: string;
  lightMode: string;
  heroTitle: string;
  heroSubtitle: string;
  inputLabel: string;
  inputPlaceholder: string;
  checkButton: string;
  checkingButton: string;
  clearButton: string;
  privacyNote: string;
  tryExamplesTitle: string;
  emptyError: string;
  rateLimitTitle: string;
  genericError: string;
  verdictSafe: string;
  verdictSuspicious: string;
  verdictLikelyScam: string;
  riskScoreLabel: string;
  confidenceLabel: string;
  confidenceLevels: Record<'low' | 'medium' | 'high', string>;
  highlightedSectionTitle: string;
  highlightedHint: string;
  reasonsTitle: string;
  linksTitle: string;
  linksNote: string;
  reputationLabel: string;
  domainAgeLabel: string;
  lookalikeLabel: string;
  officialDomainBadge: string;
  reputationStatus: Record<'clean' | 'flagged' | 'unavailable', string>;
  domainAgeDays: string;
  domainAgeUnknown: string;
  skippedTitle: string;
  adviceTitle: string;
  indiaHelplineBoxTitle: string;
  indiaHelplineSteps: string[];
  feedbackTitle: string;
  feedbackCorrectYes: string;
  feedbackCorrectNo: string;
  feedbackConsentLabel: string;
  feedbackLabelPrompt: string;
  feedbackLabelScam: string;
  feedbackLabelLegit: string;
  feedbackLabelUnsure: string;
  feedbackSubmit: string;
  feedbackThanks: string;
  shareWarningBtn: string;
  shareWarningCopied: string;
  footerDisclaimer: string;
  educationTitle: string;
  educationSubtitle: string;
  printGuideBtn: string;
  redFlagsHeading: string;
  fakeExampleHeading: string;
  whatToDoHeading: string;
}

export const TRANSLATIONS: Record<Language, TranslationDict> = {
  en: {
    appName: 'ScamShield India',
    tagline: 'Plain-language scam checker for SMS, WhatsApp, emails & links',
    navChecker: 'Check a Message',
    navScamGuide: 'Common Scams in India',
    darkMode: 'Dark mode',
    lightMode: 'Light mode',
    heroTitle: 'Is that message safe, or a scam?',
    heroSubtitle:
      'Paste a suspicious SMS, WhatsApp forward, email, or link. We explain every red flag in simple language—tuned for Indian KYC, UPI, parcel, digital arrest, and fake job scams.',
    inputLabel: 'Paste the suspicious message or link here',
    inputPlaceholder:
      'Example: "Dear customer, your bank KYC is pending and your account will be blocked in 24 hours. Update now..."',
    checkButton: 'Check Message',
    checkingButton: 'Analyzing...',
    clearButton: 'Clear',
    privacyNote:
      'Privacy first: We analyse your message in memory and discard it immediately. We never store your text and never open or visit any links.',
    tryExamplesTitle: 'Try a synthetic example:',
    emptyError: 'Please paste a message or link before clicking Check.',
    rateLimitTitle: 'Too many checks right now',
    genericError: 'Could not reach the checker service. Please try again shortly.',
    verdictSafe: 'Looks safe, stay careful',
    verdictSuspicious: 'Suspicious — verify before acting',
    verdictLikelyScam: 'Likely scam — do not trust',
    riskScoreLabel: 'Risk score',
    confidenceLabel: 'Signal confidence',
    confidenceLevels: {
      low: 'Low',
      medium: 'Medium',
      high: 'High',
    },
    highlightedSectionTitle: 'Suspicious phrases found in the message',
    highlightedHint: 'Hover or tap/focus any highlighted phrase to see why it was flagged.',
    reasonsTitle: 'Why we think so',
    linksTitle: 'Links found (shown safely, never clickable)',
    linksNote: 'Links are defanged (hxxp / [.]) and were never visited by our servers.',
    reputationLabel: 'Threat databases',
    domainAgeLabel: 'Domain age',
    lookalikeLabel: 'Impersonates',
    officialDomainBadge: 'Matches official brand domain',
    reputationStatus: {
      clean: 'Not listed in checked feeds',
      flagged: 'Flagged as malicious / phishing',
      unavailable: 'Lookup unavailable',
    },
    domainAgeDays: 'days old',
    domainAgeUnknown: 'Unknown / unavailable',
    skippedTitle: 'Checks skipped or unavailable right now',
    adviceTitle: 'What to do now',
    indiaHelplineBoxTitle: 'Need urgent help in India?',
    indiaHelplineSteps: [
      'If you lost money or shared bank details/OTP, call the National Cybercrime Helpline 1930 immediately.',
      'File a complaint online at cybercrime.gov.in as soon as possible.',
      'Call your bank using ONLY the official toll-free number printed on the back of your debit/credit card.',
      'Report spam SMS/WhatsApp messages inside your messaging app and block the sender.',
    ],
    feedbackTitle: 'Was this verdict helpful?',
    feedbackCorrectYes: 'Yes, accurate',
    feedbackCorrectNo: 'No, seems wrong',
    feedbackConsentLabel:
      'Allow storing a redacted copy (phone numbers, emails, UPI IDs & links stripped) to improve accuracy',
    feedbackLabelPrompt: 'What do you think this message is?',
    feedbackLabelScam: 'Scam',
    feedbackLabelLegit: 'Genuine',
    feedbackLabelUnsure: 'Unsure',
    feedbackSubmit: 'Send Feedback',
    feedbackThanks: 'Thank you! Your feedback helps improve ScamShield India.',
    shareWarningBtn: 'Share family WhatsApp warning',
    shareWarningCopied: 'Warning copied (without your private message)!',
    footerDisclaimer:
      'ScamShield India is an assistive tool and does not guarantee whether a message is safe or fraudulent. If you have lost money to a scam, call 1930 or report at cybercrime.gov.in immediately. Never share OTPs, PINs, or passwords with anyone.',
    educationTitle: 'Common Scams in India — Family Safety Guide',
    educationSubtitle:
      'Share this page with parents, grandparents, and students so everyone can spot common tricks before clicking or paying.',
    printGuideBtn: 'Print / Save PDF Guide',
    redFlagsHeading: 'Red Flags to Spot',
    fakeExampleHeading: 'Fake Example',
    whatToDoHeading: 'What To Do',
  },
  hi: {
    appName: 'स्कैमशील्ड इंडिया',
    tagline: 'SMS, WhatsApp, ईमेल और लिंक की जांच — सरल भाषा में',
    navChecker: 'मैसेज जांचें',
    navScamGuide: 'भारत में आम ऑनलाइन ठगी',
    darkMode: 'डार्क मोड',
    lightMode: 'लाइट मोड',
    heroTitle: 'क्या यह मैसेज असली है या ठगी (स्कैम)?',
    heroSubtitle:
      'कोई भी संदिग्ध SMS, WhatsApp फॉरवर्ड, ईमेल या लिंक पेस्ट करें। हम सरल भाषा में बताएंगे कि इसमें क्या खतरा है—नकली KYC, UPI रिफंड, बिजली बिल, पार्सल, डिजिटल अरेस्ट और फर्जी नौकरी के झांसे के लिए विशेष रूप से तैयार।',
    inputLabel: 'संदिग्ध मैसेज या लिंक यहाँ पेस्ट करें',
    inputPlaceholder:
      'उदाहरण: "आपका बैंक खाता 24 घंटे में बंद हो जाएगा, तुरंत KYC अपडेट करें..."',
    checkButton: 'मैसेज जांचें',
    checkingButton: 'जांच हो रही है...',
    clearButton: 'साफ़ करें',
    privacyNote:
      'गोपनीयता सर्वोपरि: हम आपका मैसेज सेव नहीं करते और किसी भी लिंक को कभी खोलते या विज़िट नहीं करते।',
    tryExamplesTitle: 'एक नकली उदाहरण आज़माएं:',
    emptyError: 'कृपया जांच करने से पहले कोई मैसेज या लिंक पेस्ट करें।',
    rateLimitTitle: 'अभी बहुत अधिक जांच की गई हैं',
    genericError: 'सर्वर से संपर्क नहीं हो सका। कृपया थोड़ी देर बाद प्रयास करें।',
    verdictSafe: 'सुरक्षित दिखता है, फिर भी सावधान रहें',
    verdictSuspicious: 'संदिग्ध — आगे बढ़ने से पहले पुष्टि करें',
    verdictLikelyScam: 'संभावित ठगी (स्कैम) — भरोसा न करें',
    riskScoreLabel: 'जोखिम स्कोर',
    confidenceLabel: 'संकेत विश्वसनीयता',
    confidenceLevels: {
      low: 'कम',
      medium: 'मध्यम',
      high: 'उच्च',
    },
    highlightedSectionTitle: 'मैसेज में मिले संदिग्ध हिस्से',
    highlightedHint: 'कारण देखने के लिए हाइलाइट किए गए हिस्से पर होवर या टैप करें।',
    reasonsTitle: 'हम ऐसा क्यों मानते हैं',
    linksTitle: 'मैसेज में मिले लिंक (सुरक्षित रूप में, क्लिक करने योग्य नहीं)',
    linksNote: 'लिंक को सुरक्षित बनाया गया है (hxxp / [.]) और हमारे सर्वर ने इन्हें कभी नहीं खोला।',
    reputationLabel: 'खतरा डेटाबेस',
    domainAgeLabel: 'डोमेन की उम्र',
    lookalikeLabel: 'नकल किया गया ब्रांड',
    officialDomainBadge: 'आधिकारिक ब्रांड डोमेन से मेल खाता है',
    reputationStatus: {
      clean: 'जांचे गए फीड में सूचीबद्ध नहीं',
      flagged: 'खतरनाक / फ़िशिंग के रूप में चिह्नित',
      unavailable: 'जानकारी उपलब्ध नहीं',
    },
    domainAgeDays: 'दिन पुराना',
    domainAgeUnknown: 'अज्ञात / उपलब्ध नहीं',
    skippedTitle: 'कुछ जांच अभी उपलब्ध नहीं थीं',
    adviceTitle: 'अभी क्या करें',
    indiaHelplineBoxTitle: 'भारत में तुरंत मदद चाहिए?',
    indiaHelplineSteps: [
      'यदि पैसे कट गए हैं या OTP/पिन साझा हो गया है, तो तुरंत राष्ट्रीय साइबर क्राइम हेल्पलाइन 1930 पर कॉल करें।',
      'जितनी जल्दी हो सके cybercrime.gov.in पर ऑनलाइन शिकायत दर्ज करें।',
      'अपने बैंक से संपर्क करने के लिए केवल अपने डेबिट/क्रेडिट कार्ड के पीछे छपे आधिकारिक नंबर का उपयोग करें।',
      'SMS या WhatsApp ऐप में भेजने वाले को ब्लॉक करें और स्पैम रिपोर्ट करें।',
    ],
    feedbackTitle: 'क्या यह परिणाम सही था?',
    feedbackCorrectYes: 'हाँ, सही था',
    feedbackCorrectNo: 'नहीं, गलत लगा',
    feedbackConsentLabel:
      'सटीकता सुधारने के लिए फोन नंबर, ईमेल और लिंक हटाकर (redacted) संदेश सहेजने की अनुमति दें',
    feedbackLabelPrompt: 'आपके अनुसार यह मैसेज क्या है?',
    feedbackLabelScam: 'ठगी (Scam)',
    feedbackLabelLegit: 'असली (Genuine)',
    feedbackLabelUnsure: 'पता नहीं',
    feedbackSubmit: 'फीडबैक भेजें',
    feedbackThanks: 'धन्यवाद! आपका फीडबैक सेवा को बेहतर बनाने में मदद करता है।',
    shareWarningBtn: 'परिवार के WhatsApp ग्रुप के लिए चेतावनी कॉपी करें',
    shareWarningCopied: 'चेतावनी कॉपी हो गई (बिना आपके निजी मैसेज के)!',
    footerDisclaimer:
      'स्कैमशील्ड इंडिया केवल एक सहायक टूल है और किसी मैसेज के सुरक्षित या धोखाधड़ी होने की गारंटी नहीं देता। यदि आप ठगी का शिकार हुए हैं, तो तुरंत 1930 पर कॉल करें या cybercrime.gov.in पर रिपोर्ट करें। कभी भी किसी को OTP, PIN या पासवर्ड न बताएं।',
    educationTitle: 'भारत में आम ऑनलाइन ठगी — परिवार सुरक्षा गाइड',
    educationSubtitle:
      'यह जानकारी अपने माता-पिता, दादा-दादी और छात्रों के साथ साझा करें ताकि कोई भी लिंक दबाने या पैसे भेजने से पहले ठगी पहचान सके।',
    printGuideBtn: 'प्रिंट / PDF गाइड सेव करें',
    redFlagsHeading: 'पहचानने के संकेत',
    fakeExampleHeading: 'नकली उदाहरण',
    whatToDoHeading: 'क्या करें',
  },
};
