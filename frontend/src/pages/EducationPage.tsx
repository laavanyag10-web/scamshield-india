import { Printer } from 'lucide-react';
import type { Language, TranslationDict } from '../i18n/translations';

interface ScamGuideItem {
  id: string;
  titleEn: string;
  titleHi: string;
  summaryEn: string;
  summaryHi: string;
  fakeExample: string;
  redFlagsEn: string[];
  redFlagsHi: string[];
  actionEn: string;
  actionHi: string;
}

const SCAM_GUIDE_ITEMS: ScamGuideItem[] = [
  {
    id: 'fake-kyc',
    titleEn: '1. Fake Bank KYC / PAN Block Alerts',
    titleHi: '1. नकली बैंक KYC / PAN ब्लॉक अलर्ट',
    summaryEn:
      'Messages claiming your bank account, card, or wallet will be blocked today unless you update KYC or PAN through a link.',
    summaryHi:
      'ऐसे मैसेज जिनमें दावा किया जाता है कि लिंक के जरिए KYC या PAN अपडेट न करने पर आज ही खाता बंद हो जाएगा।',
    fakeExample:
      '"Dear customer, your SBI account will be blocked in 24 hours. Update KYC at hxxps://sbi-kyc-update[.]test"',
    redFlagsEn: [
      'Urgent 24-hour freeze threat',
      'Lookalike link instead of official bank website',
      'Asks for OTP, ATM PIN, CVV, or customer ID',
    ],
    redFlagsHi: [
      '24 घंटे में खाता बंद करने की जल्दी और धमकी',
      'असली बैंक वेबसाइट की जगह मिलता-जुलता नकली लिंक',
      'OTP, पिन, CVV या पासवर्ड मांगना',
    ],
    actionEn: 'Open your bank’s official app directly or visit your branch. Never click KYC links in SMS.',
    actionHi: 'सीधे अपने बैंक का आधिकारिक ऐप खोलें या शाखा जाएं। SMS में आए KYC लिंक पर क्लिक न करें।',
  },
  {
    id: 'upi-qr',
    titleEn: '2. UPI Collect Request & QR Code Refund Tricks',
    titleHi: '2. UPI कलेक्ट रिक्वेस्ट और QR कोड रिफंड झांसा',
    summaryEn:
      'Scammers pretend to send a cashback, refund, or OLX advance payment, and ask you to scan a QR code or enter your UPI PIN.',
    summaryHi:
      'ठग कैशबैक, रिफंड या OLX पेमेंट भेजने का नाटक करके QR कोड स्कैन करने या UPI PIN डालने को कहते हैं।',
    fakeExample: '"Scan this QR code in PhonePe and enter your UPI PIN to receive Rs 2,500 refund."',
    redFlagsEn: [
      'Asks you to enter UPI PIN to RECEIVE money',
      'Sends a "Collect / Pay" request instead of sending funds',
    ],
    redFlagsHi: [
      'पैसे पाने के लिए UPI PIN डालने को कहना',
      'पैसे भेजने के बजाय Collect/Pay रिक्वेस्ट भेजना',
    ],
    actionEn: 'Remember: You NEVER enter a UPI PIN to receive money. PIN is only for sending money out.',
    actionHi: 'याद रखें: पैसे प्राप्त करने के लिए कभी UPI PIN नहीं डालना पड़ता। पिन डालने से पैसे कटते हैं।',
  },
  {
    id: 'digital-arrest',
    titleEn: '3. "Digital Arrest" & Fake Police / CBI / TRAI Calls',
    titleHi: '3. "डिजिटल अरेस्ट" और नकली पुलिस / CBI / TRAI कॉल',
    summaryEn:
      'Callers impersonate Police, CBI, Customs, or TRAI claiming your Aadhaar or parcel is linked to a crime and force you onto a video call.',
    summaryHi:
      'कॉल करने वाले पुलिस, CBI, कस्टम्स या TRAI अधिकारी बनकर वीडियो कॉल पर रखते हैं और गिरफ्तारी की धमकी देकर पैसे मांगते हैं।',
    fakeExample:
      '"CBI Cyber Cell: Your Aadhaar is linked to money laundering. Stay on Skype video call for digital arrest."',
    redFlagsEn: [
      'Demands you stay on Skype/WhatsApp video call and tell nobody',
      'Asks you to transfer savings to an "RBI verification account"',
    ],
    redFlagsHi: [
      'वीडियो कॉल पर बने रहने और किसी को न बताने का दबाव',
      'बचत राशि को जांच के नाम पर किसी खाते में ट्रांसफर करने को कहना',
    ],
    actionEn: 'Indian law enforcement NEVER conducts "digital arrest". Disconnect immediately and call 1930.',
    actionHi: 'भारत में पुलिस कभी "डिजिटल अरेस्ट" नहीं करती। तुरंत कॉल काटें और 1930 पर रिपोर्ट करें।',
  },
  {
    id: 'electricity-bill',
    titleEn: '4. Electricity Disconnection Tonight Alerts',
    titleHi: '4. आज रात बिजली कटने की धमकी वाले मैसेज',
    summaryEn:
      'SMS claiming your electricity connection will be cut at 9:30 PM tonight and telling you to call a personal 10-digit mobile number.',
    summaryHi:
      'मैसेज में लिखा होता है कि पिछला बिल अपडेट न होने के कारण आज रात बिजली काट दी जाएगी और एक पर्सनल मोबाइल नंबर पर कॉल करने को कहा जाता है।',
    fakeExample: '"Your power will be disconnected tonight 9:30 PM. Call electricity officer +91 90000 12345."',
    redFlagsEn: [
      'Uses a personal 10-digit mobile number',
      'Asks you to install AnyDesk/TeamViewer to "update" the bill',
    ],
    redFlagsHi: [
      'आधिकारिक हेल्पलाइन की जगह सामान्य 10 अंकों का मोबाइल नंबर',
      'बिल अपडेट करने के नाम पर AnyDesk या TeamViewer डाउनलोड कराना',
    ],
    actionEn: 'Check your consumer number inside your official electricity board app or UPI biller history.',
    actionHi: 'अपने बिजली बोर्ड के आधिकारिक ऐप या UPI ऐप से ही बिल की स्थिति जांचें।',
  },
  {
    id: 'parcel-customs',
    titleEn: '5. Fake Parcel / India Post / Customs Detention',
    titleHi: '5. नकली पार्सल / इंडिया पोस्ट / कस्टम्स नोटिस',
    summaryEn:
      'Claims a courier parcel is stuck due to wrong address or customs duty and asks for a small card payment or personal details.',
    summaryHi:
      'पता अधूरा होने या कस्टम्स शुल्क के नाम पर लिंक भेजकर कार्ड की जानकारी या फीस मांगी जाती है।',
    fakeExample: '"India Post: Parcel on hold due to incomplete address. Pay Rs 25 redelivery fee at indiapost-help[.]test"',
    redFlagsEn: [
      'Non-official domain (not indiapost.gov.in)',
      'Asks for credit/debit card details for tiny "redelivery fees"',
    ],
    redFlagsHi: [
      'आधिकारिक सरकारी वेबसाइट (indiapost.gov.in) से अलग डोमेन',
      'छोटी फीस के बहाने कार्ड नंबर और CVV मांगना',
    ],
    actionEn: 'Track shipments only on the official courier website using the tracking ID from the sender.',
    actionHi: 'पार्सल केवल कूरियर कंपनी की आधिकारिक वेबसाइट पर जाकर ट्रैक करें।',
  },
  {
    id: 'job-internship',
    titleEn: '6. Fake Internships & Telegram "Like & Earn" Tasks',
    titleHi: '6. फर्जी इंटर्नशिप और टेलीग्राम "लाइक व कमाई" टास्क',
    summaryEn:
      'Offers high daily income for liking YouTube videos or Google reviews, or asks students for a "registration/offer letter fee".',
    summaryHi:
      'वीडियो लाइक करने पर रोजाना हजारों कमाने का लालच, या इंटर्नशिप के ऑफर लेटर के नाम पर रजिस्ट्रेशन फीस मांगना।',
    fakeExample:
      '"Earn Rs 5000/day liking YouTube videos! No interview. Pay Rs 999 refundable deposit on Telegram."',
    redFlagsEn: [
      'Recruiter only uses Telegram/WhatsApp or Gmail/Yahoo addresses',
      'Demands refundable deposits, kit fees, or prepaid task top-ups',
    ],
    redFlagsHi: [
      'रिक्रूटर केवल टेलीग्राम/व्हाट्सएप या मुफ्त ईमेल से बात करता है',
      'ऑफर लेटर या टास्क के नाम पर पहले पैसे जमा करने को कहना',
    ],
    actionEn: 'Legitimate employers and internships NEVER charge candidates a fee to get hired.',
    actionHi: 'कोई भी असली कंपनी नौकरी या इंटर्नशिप देने के लिए आपसे पैसे नहीं मांगती।',
  },
];

interface EducationPageProps {
  lang: Language;
  t: TranslationDict;
}

export function EducationPage({ lang, t }: EducationPageProps) {
  return (
    <div className="space-y-6">
      <div className="flex flex-col gap-4 rounded-2xl border border-slate-200 bg-white p-6 shadow-sm dark:border-slate-800 dark:bg-slate-900 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h1 className="text-2xl font-extrabold tracking-tight sm:text-3xl">{t.educationTitle}</h1>
          <p className="mt-2 text-base text-slate-700 dark:text-slate-300">{t.educationSubtitle}</p>
        </div>
        <button
          type="button"
          onClick={() => window.print()}
          className="no-print inline-flex shrink-0 items-center gap-2 rounded-xl border border-slate-300 bg-slate-100 px-4 py-2.5 text-sm font-semibold text-slate-900 hover:bg-slate-200 dark:border-slate-700 dark:bg-slate-800 dark:text-slate-100 dark:hover:bg-slate-700"
        >
          <Printer className="h-4 w-4" aria-hidden="true" />
          {t.printGuideBtn}
        </button>
      </div>

      <div className="grid gap-5 md:grid-cols-2">
        {SCAM_GUIDE_ITEMS.map((item) => (
          <article
            key={item.id}
            className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm dark:border-slate-800 dark:bg-slate-900"
          >
            <h2 className="text-lg font-bold text-slate-900 dark:text-white">
              {lang === 'hi' ? item.titleHi : item.titleEn}
            </h2>
            <p className="mt-2 text-sm leading-relaxed text-slate-700 dark:text-slate-300">
              {lang === 'hi' ? item.summaryHi : item.summaryEn}
            </p>

            <div className="mt-3 rounded-xl bg-slate-100 p-3 text-xs font-mono text-slate-800 dark:bg-slate-950 dark:text-slate-200">
              <span className="block font-sans font-semibold uppercase tracking-wide text-slate-500 dark:text-slate-400">
                {t.fakeExampleHeading}
              </span>
              <span className="mt-1 block">{item.fakeExample}</span>
            </div>

            <div className="mt-3">
              <h3 className="text-xs font-bold uppercase tracking-wide text-red-700 dark:text-red-400">
                {t.redFlagsHeading}
              </h3>
              <ul className="mt-1 list-disc space-y-1 pl-5 text-sm text-slate-800 dark:text-slate-200">
                {(lang === 'hi' ? item.redFlagsHi : item.redFlagsEn).map((rf) => (
                  <li key={rf}>{rf}</li>
                ))}
              </ul>
            </div>

            <div className="mt-3 rounded-xl border border-emerald-200 bg-emerald-50 p-3 text-sm text-emerald-950 dark:border-emerald-900 dark:bg-emerald-950/40 dark:text-emerald-100">
              <span className="font-bold">{t.whatToDoHeading}: </span>
              {lang === 'hi' ? item.actionHi : item.actionEn}
            </div>
          </article>
        ))}
      </div>
    </div>
  );
}
