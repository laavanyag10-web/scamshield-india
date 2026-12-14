export interface ExampleMessage {
  id: string;
  labelEn: string;
  labelHi: string;
  kind: 'scam' | 'legit';
  text: string;
}

export const EXAMPLE_MESSAGES: ExampleMessage[] = [
  {
    id: 'fake-kyc',
    labelEn: 'Fake Bank KYC + Lookalike Link',
    labelHi: 'नकली बैंक KYC + मिलता-जुलता लिंक',
    kind: 'scam',
    text: 'Dear customer, your SBI YONO account will be blocked within 24 hours because your KYC is pending. Update PAN and OTP immediately at https://sbi-kyc-update.xyz/verify',
  },
  {
    id: 'upi-qr',
    labelEn: 'UPI QR Refund Trick',
    labelHi: 'UPI QR रिफंड झांसा',
    kind: 'scam',
    text: 'Cashback refund of Rs 2,499 approved! Scan this QR code and enter your UPI PIN to receive money into your account.',
  },
  {
    id: 'electricity',
    labelEn: 'Electricity Cut Threat',
    labelHi: 'बिजली कनेक्शन कटने की धमकी',
    kind: 'scam',
    text: 'Dear consumer your electricity power will be disconnected tonight at 9:30 PM because previous month bill was not updated. Call electricity officer +91 90000 12345.',
  },
  {
    id: 'fake-job',
    labelEn: 'Paid Internship / Task Scam',
    labelHi: 'फर्जी नौकरी / इंटर्नशिप',
    kind: 'scam',
    text: 'Work from home job! Like and subscribe YouTube task, earn Rs 5000 per day. No interview, pay Rs 999 refundable registration fee. Message HR on Telegram.',
  },
  {
    id: 'legit-otp',
    labelEn: 'Genuine Bank OTP (Safe Example)',
    labelHi: 'असली बैंक OTP (सुरक्षित उदाहरण)',
    kind: 'legit',
    text: '482910 is your OTP for purchase of Rs 799 at BookStore on HDFC Bank Card XX4321. Valid for 5 minutes. Never share this OTP with anyone.',
  },
];
