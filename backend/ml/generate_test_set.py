"""Generate a separate, hand-crafted held-out evaluation dataset (220 balanced examples).

These templates and edge-case hard negatives are kept strictly disjoint from
synthetic_train.csv so evaluation honestly tests generalization and false positives.
"""

import csv
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent / "data"
TEST_CSV = DATA_DIR / "test_set.csv"

# Hand-written held-out examples: (text, label: 1=scam / 0=legit, category)
HAND_WRITTEN_EXAMPLES: list[tuple[str, int, str]] = [
    # --- SCAMS (110) ---
    # Fake KYC & Bank Alerts (20)
    ("Notice: SBI YONO access has been temporarily restricted. Re-verify PAN at hxxps://sbi-rekyc[.]test/login today.", 1, "fake_kyc"),
    ("HDFC Alert: Your debit card points worth Rs 4,900 expire tonight. Redeem at https://hdfc-points-claim.test/go", 1, "fake_kyc"),
    ("ICICI Bank: Your account will be frozen in 12 hours due to incomplete e-KYC. Click icici-kyc-help.test", 1, "fake_kyc"),
    ("Dear Axis customer, PAN is not linked to your savings account. Avoid penalty by updating at axis-pan-update.test", 1, "fake_kyc"),
    ("Kotak NetBanking blocked! Confirm your customer ID and password immediately at https://kotak-unlock.test", 1, "fake_kyc"),
    ("PNB Care: Submit your Aadhaar and ATM PIN to keep mobile banking active. Visit pnb-verify-kyc.test", 1, "fake_kyc"),
    ("Aapka bank khata aaj raat 11 baje band kar diya jayega, KYC poora karne ke liye link kholen https://bank-kyc.test", 1, "fake_kyc"),
    ("K Y C pending! Your bank wallet is suspended. Send 0TP on 9000055555 to reactivate.", 1, "fake_kyc"),
    ("Canara Bank Urgent: Your FASTag wallet is blacklisted. Update vehicle KYC at fastag-rekyc.test", 1, "fake_kyc"),
    ("Bank of Baroda: Your ATM card is deactivated. Share CVV and expiry date to unblock.", 1, "fake_kyc"),
    ("चेतावनी: आपका एसबीआई खाता 24 घंटे में बंद हो जाएगा। केवाईसी पूरा करने के लिए https://sbi-alert.test पर जाएं।", 1, "fake_kyc"),
    ("पैन कार्ड लिंक न होने से आपका बैंक अकाउंट फ्रीज हो गया है। तुरंत ओटीपी बताएं।", 1, "fake_kyc"),
    ("IDFC First Bank alert: Suspicious login detected. Cancel by entering your MPIN at idfc-cancel.test", 1, "fake_kyc"),
    ("Yes Bank security team: Verify your debit card PIN within 2 hours or account will close.", 1, "fake_kyc"),
    ("Your Aadhaar biometrics are locked by UIDAI. Unlock immediately via https://uidai-unlock-desk.test", 1, "fake_kyc"),
    ("EPFO Alert: Your PF withdrawal of Rs 48,000 is on hold. Update bank details at epfo-claim-desk.test", 1, "fake_kyc"),
    ("Income Tax Refund of Rs 14,500 approved. Verify bank card details at https://incometax-refunds.test", 1, "fake_kyc"),
    ("RBI Notice: Your savings account exceeds limit, pay verification charge to avoid freeze.", 1, "fake_kyc"),
    ("Dear customer, SIM will be deactivated in 4 hours because eKYC expired. Call 9000066666 now.", 1, "fake_kyc"),
    ("कृपया अपना आधार और पैन कार्ड नंबर भेजें वरना आपका वॉलेट बंद कर दिया जाएगा।", 1, "fake_kyc"),

    # UPI / QR / Remote Access Scams (18)
    ("OLX Buyer: I am paying advance Rs 8,000. Scan this QR code in PhonePe and enter PIN to receive money.", 1, "upi_refund"),
    ("Paytm Bonus: You got Rs 1,999 cashback. Open Paytm, approve collect request and enter UPI PIN to claim.", 1, "upi_refund"),
    ("GPay scratch card reward Rs 2,500! Click gpay-reward-claim.test and enter PIN to credit your bank.", 1, "upi_refund"),
    ("Sir I mistakenly sent Rs 5,000 to your UPI. Please scan QR to send back or accept my collect request.", 1, "upi_refund"),
    ("Army officer selling bike on OLX. Pay Rs 2,000 refundable transport fee via UPI to book delivery.", 1, "upi_refund"),
    ("Your Swiggy refund of Rs 640 failed. Download AnyDesk app and tell 9-digit code to executive.", 1, "remote_access"),
    ("Flipkart Support: To process instant refund, install TeamViewer QuickSupport and share screen.", 1, "remote_access"),
    ("Amazon customer care: Open QuickSupport app so we can verify your bank refund.", 1, "remote_access"),
    ("आपका रिफंड अटका हुआ है। पैसे पाने के लिए यह क्यूआर कोड स्कैन करें और यूपीआई पिन डालें।", 1, "upi_refund"),
    ("PhonePe cashback milne wala hai, bas Rs 10 pay karke collect request approve karo.", 1, "upi_refund"),
    ("Merchant verification: Send Rs 199 to receive Rs 1,999 instant cashback in your BHIM app.", 1, "upi_refund"),
    ("Customer care: Download verification apk file from https://support-apk-help.test to get refund.", 1, "remote_access"),
    ("Zomato refund desk: Share your debit card number and OTP received on SMS for instant reversal.", 1, "upi_refund"),
    ("Rent deposit refund: Scan QR code to receive Rs 15,000 back from landlord.", 1, "upi_refund"),
    ("Pay Rs 500 refundable security charge to receive your Rs 20,000 loan disbursement.", 1, "upi_refund"),
    ("Install RustDesk and share your screen so our KYC officer can complete verification.", 1, "remote_access"),
    ("UPI Lite activation bonus Rs 500! Enter UPI PIN on https://upi-bonus-claim.test", 1, "upi_refund"),
    ("स्क्रीन शेयर करके ओटीपी दिखाएं तभी रिफंड प्रोसेस होगा।", 1, "remote_access"),

    # Utility & Traffic Challan Threats (14)
    ("Dear consumer your electricity power will be disconnected tonight at 9:30 PM due to unpaid bill. Call +919000077777.", 1, "utility_threat"),
    ("MSEDCL Urgent: Previous month electricity bill not updated in system. Contact officer 9000088888 to avoid cut.", 1, "utility_threat"),
    ("Tata Power Notice: Meter connection will be cut off within 2 hours. Pay at https://tatapower-billpay.test", 1, "utility_threat"),
    ("Indane Gas supply termination warning! Update bill receipt with executive 9000099999 today.", 1, "utility_threat"),
    ("BSES Rajdhani: Aaj raat aapki bijli kat jayegi kyunki bill update nahi hua. Call 9000012345.", 1, "utility_threat"),
    ("eChallan Notice: Vehicle caught jumping signal. Download challan APK at https://echallan-pay.test", 1, "utility_threat"),
    ("BESCOM Alert: Power supply will be disconnected tonight. Verify last bill on WhatsApp 9000054321.", 1, "utility_threat"),
    ("Water board final warning: Connection will be terminated tomorrow unless you pay via http://192.168.55.10/bill", 1, "utility_threat"),
    ("बिजली विभाग की आखिरी चेतावनी: आज रात 10 बजे कनेक्शन काट दिया जाएगा। तुरंत 9000011223 पर कॉल करें।", 1, "utility_threat"),
    ("Adani Electricity: Bill payment failed. Avoid disconnection tonight by calling 9000033445.", 1, "utility_threat"),
    ("FASTag blacklisting notice: Pay Rs 500 penalty within 6 hours at https://nhai-fastag-pay.test", 1, "utility_threat"),
    ("IGL Piped Gas bill unpaid! Supply stops tonight 8 PM. Contact billing desk 9000077889.", 1, "utility_threat"),
    ("Municipal property tax warrant issued. Settle immediately at https://tax-clearance-now.test", 1, "utility_threat"),
    ("Traffic police fine pending for your car. Pay before court notice at https://parivahan-fine.test", 1, "utility_threat"),

    # Delivery & Customs Scams (14)
    ("India Post: Your registered parcel could not be delivered due to wrong pin code. Update address at https://indiapost-track.test", 1, "delivery_customs"),
    ("BlueDart Express: Shipment held at warehouse. Pay Rs 45 redelivery fee at bluedart-redeliver.test", 1, "delivery_customs"),
    ("FedEx Mumbai Customs: A parcel with your Aadhaar contains illegal drugs and passports. Call immediately.", 1, "delivery_customs"),
    ("DHL Alert: Your international package is detained by customs. Pay clearance fee Rs 3,500.", 1, "delivery_customs"),
    ("Delhivery: Package address incomplete, link expires in 12 hours: https://delhivery-address.test", 1, "delivery_customs"),
    ("DTDC Courier: Confirm your card details for Rs 25 address correction charge at dtdc-support.test", 1, "delivery_customs"),
    ("आपका इंडिया पोस्ट पार्सल अधूरे पते के कारण रुका है। लिंक पर पता अपडेट करें: https://dak-parcel.test", 1, "delivery_customs"),
    ("Customs officer notice: Pay customs duty via gift card or UPI to release your gift parcel.", 1, "delivery_customs"),
    ("Speed Post parcel returned to warehouse twice. Re-schedule delivery for Rs 20 at speedpost-rebook.test", 1, "delivery_customs"),
    ("Courier alert: Contraband detected in parcel booked under your PAN. Stay on line for police transfer.", 1, "delivery_customs"),
    ("Ecom Express: COD parcel waiting, verify OTP and pay processing fee at ecom-verify.test", 1, "delivery_customs"),
    ("Airport Customs: Your friend sent iPhone and cash from UK, pay Rs 18,000 clearance charge.", 1, "delivery_customs"),
    ("Parcel detained at Delhi airport. Upload Aadhaar and pay Rs 2,500 verification charge.", 1, "delivery_customs"),
    ("पार्सल छुड़ाने के लिए कस्टम्स फीस जमा करें वरना पुलिस केस दर्ज होगा।", 1, "delivery_customs"),

    # Authority / Digital Arrest Scams (14)
    ("Mumbai Cyber Crime Cell: Your Aadhaar is linked to money laundering. Stay on Skype video call for digital arrest.", 1, "authority_impersonation"),
    ("TRAI automated warning: All mobile numbers under your ID will be blocked in 2 hours for illegal ads.", 1, "authority_impersonation"),
    ("CBI Investigation Notice: Arrest warrant issued against you. Do not disconnect WhatsApp video call.", 1, "authority_impersonation"),
    ("Supreme Court e-notice: Non-bailable warrant for unpaid tax. Transfer security deposit to clear your name.", 1, "authority_impersonation"),
    ("Narcotics Control Bureau: Stay on video call investigation and transfer savings to RBI verification account.", 1, "authority_impersonation"),
    ("Delhi Police Cyber Cell: FIR registered against your PAN card. Verify bank balance by transferring to safe account.", 1, "authority_impersonation"),
    ("डिजिटल अरेस्ट वारंट जारी! सीबीआई अधिकारी से वीडियो कॉल पर जुड़े रहें और किसी को न बताएं।", 1, "authority_impersonation"),
    ("Enforcement Directorate (ED) notice: Your bank accounts are frozen under PMLA case. Call investigating officer 9000019999.", 1, "authority_impersonation"),
    ("Department of Telecom (DoT): Your SIM card is used for harassment. Legal action within 4 hours.", 1, "authority_impersonation"),
    ("Cyber police warning: Illegal content traced to your IP address. Pay fine online at https://cybercell-fine.test", 1, "authority_impersonation"),
    ("Court summons issued in your name! Avoid arrest by paying bail deposit via UPI today.", 1, "authority_impersonation"),
    ("Customs & NCB joint notice: Video call statement mandatory within 30 minutes.", 1, "authority_impersonation"),
    ("Aadhaar misuse FIR filed in Lucknow. Transfer funds for RBI audit to avoid immediate arrest.", 1, "authority_impersonation"),
    ("ट्राई की तरफ से आखिरी चेतावनी: 2 घंटे में आपका नंबर बंद हो जाएगा, पुलिस जांच के लिए 1 दबाएं।", 1, "authority_impersonation"),

    # Job, Internship, Task & Investment Scams (20)
    ("Part-time WFH opportunity! Like YouTube videos & earn Rs 3,000 to Rs 8,000 daily. Join Telegram @task_earn_fake.", 1, "job_internship"),
    ("Google Map review job: Earn Rs 150 per review, daily payout! Message HR on WhatsApp +919000024680.", 1, "job_internship"),
    ("Congratulations! Selected at TCS without interview! Pay Rs 1,500 refundable training kit fee to tcs-hr@gmail.com.", 1, "job_internship"),
    ("Infosys remote internship Rs 35,000/month stipend. Direct joining, pay Rs 750 offer letter fee.", 1, "job_internship"),
    ("Amazon data entry job from home! No experience needed, earn Rs 45,000/month. Pay registration fee Rs 500.", 1, "job_internship"),
    ("Prepaid Telegram task: Deposit Rs 1,000 and get Rs 1,300 back in 10 minutes! Guaranteed payout.", 1, "job_internship"),
    ("Hotel rating task WFH: Complete 20 simple tasks daily for Rs 4,000 income. Contact recruiter on Telegram.", 1, "job_internship"),
    ("घर बैठे रोजाना 3000 कमाएं! सिर्फ वीडियो लाइक और सब्सक्राइब करें, कोई इंटरव्यू नहीं।", 1, "job_internship"),
    ("VIP Institutional Trading Group: 15% daily guaranteed profit in NSE options! Join link https://vip-stocks.test", 1, "investment_scam"),
    ("Double your money in 48 hours via our AI crypto arbitrage bot! Minimum deposit Rs 5,000 USDT.", 1, "investment_scam"),
    ("SEBI registered? No need—our VIP stock tip group gives 100% risk-free jackpot calls on WhatsApp.", 1, "investment_scam"),
    ("Selected for Wipro internship! Buy laptop from our vendor first, company will reimburse Rs 60,000 later.", 1, "job_internship"),
    ("Flipkart product promoter job: Earn Rs 2,500/day. Pay Rs 499 ID activation fee.", 1, "job_internship"),
    ("KBC Winner Alert! Your WhatsApp number won Rs 25,00,000 lottery. Pay Rs 8,500 file charge to claim.", 1, "prize_lottery"),
    ("Lucky draw winner! Claim your free iPhone 16 Pro by paying Rs 999 shipping charge at https://gift-win.test", 1, "prize_lottery"),
    ("बधाई हो! आपने केबीसी में 25 लाख की लॉटरी जीती है। प्रोसेसिंग फीस जमा करें।", 1, "prize_lottery"),
    ("Crypto mining cloud plan: Invest Rs 10,000 and withdraw Rs 2,000 every single day guaranteed.", 1, "investment_scam"),
    ("Urgent hiring! Airport ground staff job, no exam, pay Rs 2,500 uniform & joining fee.", 1, "job_internship"),
    ("Campus ambassador internship: Pay Rs 399 registration fee to unlock Rs 25,000 stipend.", 1, "job_internship"),
    ("Diwali Bumper Cashback Rs 10,000! Click https://diwali-cashback.test and enter card details.", 1, "prize_lottery"),

    # Subtle scams without links (10)
    ("Hello, this is SBI manager calling from 9000011199. Your YONO KYC is pending, tell me the 6 digit OTP on your phone.", 1, "subtle_scam"),
    ("Bhai jaldi Rs 5000 bhej do mera UPI kaam nahi kar raha, hospital emergency hai kal wapas kar dunga.", 1, "subtle_scam"),
    ("Sir your loan of Rs 3 lakh is approved without CIBIL. Just send Rs 1,800 processing charge to complete file.", 1, "subtle_scam"),
    ("Dear student, your scholarship of Rs 20,000 is ready. Pay Rs 300 verification charge to release funds.", 1, "subtle_scam"),
    ("Congratulations you got selected for online typing work. Deposit Rs 1,200 security money before first project.", 1, "subtle_scam"),
    ("Your credit card limit can be upgraded to Rs 5 lakh free. Share card number, expiry and CVV with agent.", 1, "subtle_scam"),
    ("Hello I am from courier company, parcel returned. Send Rs 50 via UPI collect request for second attempt.", 1, "subtle_scam"),
    ("Your PAN card has duplicate entry, legal penalty Rs 10,000 unless you pay settlement today.", 1, "subtle_scam"),
    ("Make Rs 50,000 weekly by joining our VIP telegram binary trading channel, 100% winning signals.", 1, "subtle_scam"),
    ("Aapka gas subsidy Rs 4,800 aaya hai, claim karne ke liye apna ATM PIN aur OTP bataiye.", 1, "subtle_scam"),

    # --- LEGITIMATE MESSAGES (110, including hard negatives!) ---
    # Genuine Bank OTPs & Alerts (25)
    ("847291 is your OTP for transaction of Rs 1,250.00 at Swiggy using HDFC Bank Card XX9012. Valid for 10 mins. Never share OTP with anyone.", 0, "legit_otp"),
    ("Dear Customer, OTP for SBI NetBanking login is 392014. Do not share this OTP with anyone including SBI staff.", 0, "legit_otp"),
    ("ICICI Bank: 519204 is the OTP for your UPI registration. Never share it with anyone.", 0, "legit_otp"),
    ("Axis Bank A/c XX4821 debited for INR 450.00 on 14-Dec-26 via UPI/384729102. Avl Bal INR 18,420.50.", 0, "legit_txn"),
    ("Rs 2,500.00 credited to your Kotak Bank A/c XX1120 via NEFT from Employer Payroll. Available balance: Rs 42,100.00.", 0, "legit_txn"),
    ("Your SBI Credit Card XX7741 statement for Dec 2026 is generated. Total due: Rs 6,340. Min due: Rs 320. Pay via SBI Card app.", 0, "legit_bank"),
    ("HDFC Bank: Thank you for your credit card payment of Rs 12,000 received on 13-Dec. Updated limit available in app.", 0, "legit_bank"),
    ("Bank of Baroda: Your cheque no. 441920 for Rs 15,000 has been cleared. Check passbook in bob World app.", 0, "legit_bank"),
    ("PNB Advisory: Bank never asks for OTP, PIN, CVV or remote screen-sharing apps. Report fraud at 1930.", 0, "legit_advisory"),
    ("RBI Kehta Hai: Never scan a QR code or enter UPI PIN to receive money. Stay alert, stay safe.", 0, "legit_advisory"),
    ("Your SIP of Rs 2,000 in Nifty 50 Index Fund was processed successfully. Units will reflect in 2 business days.", 0, "legit_finance"),
    ("Your annual Re-KYC is due in 30 days as per RBI guidelines. Please visit your nearest SBI branch or update via YONO app.", 0, "legit_hard_neg_kyc"),
    ("HDFC Bank reminder: Update your communication address at your home branch or inside NetBanking > Profile.", 0, "legit_hard_neg_kyc"),
    ("Your debit card ending 3321 has been dispatched via India Post. Track inside ICICI iMobile app.", 0, "legit_bank"),
    ("Alert: International usage on your Axis Bank card is disabled by default. Enable anytime inside Axis Mobile app.", 0, "legit_bank"),
    ("UPI AutoPay mandate of Rs 199 for Spotify India executed successfully from your bank account.", 0, "legit_txn"),
    ("Your FD #992817 of Rs 50,000 has been renewed for 1 year at 7.1% p.a. View receipt in netbanking.", 0, "legit_bank"),
    ("Paytm: Paid Rs 120 to Sharma Tea Stall successfully. UPI Ref No 432910482910.", 0, "legit_upi"),
    ("PhonePe: Received Rs 500 from Rahul Verma in your SBI account. Check balance in PhonePe history.", 0, "legit_upi"),
    ("GPay: Your electricity bill payment of Rs 1,420 to BESCOM was successful.", 0, "legit_upi"),
    ("आपका एचडीएफसी बैंक ओटीपी 618294 है। सुरक्षा के लिए यह ओटीपी किसी के साथ शेयर न करें।", 0, "legit_hindi"),
    ("आपके खाते XX2910 में Rs 5,000.00 जमा हुए हैं। किसी सहायता के लिए आधिकारिक बैंक ऐप का उपयोग करें।", 0, "legit_hindi"),
    ("Reminder: Never share your ATM PIN or CVV even with someone claiming to be a bank manager.", 0, "legit_advisory"),
    ("Your NEFT transfer of Rs 8,500 to Mother has been settled. Ref: HDFC00291847.", 0, "legit_txn"),
    ("Cardless cash withdrawal OTP is 729104. Valid for 15 minutes at SBI ATM. Never share OTP.", 0, "legit_otp"),

    # Genuine Delivery, Utility, Telecom & Govt Notifications (25)
    ("Amazon.in: Your package of Logitech Mouse will be delivered today by 8 PM. Share OTP 4821 only at doorstep.", 0, "legit_delivery"),
    ("Flipkart: Your order #OD4928174 is out for delivery. Delivery executive will ask for 4-digit OTP at handover.", 0, "legit_delivery"),
    ("BlueDart: Waybill 7482910472 delivered and signed by Guard. Thank you for shipping with us.", 0, "legit_delivery"),
    ("Delhivery: Your shipment from Decathlon is scheduled for delivery tomorrow between 10 AM and 6 PM.", 0, "legit_delivery"),
    ("India Post: Article EQ482910482IN dispatched from Mumbai NSH. Track on https://www.indiapost.gov.in", 0, "legit_delivery"),
    ("Tata Power: Bill #TP29184 for Dec 2026 is Rs 1,840, due on 28-Dec-2026. Pay on Tata Power app or official portal.", 0, "legit_utility"),
    ("BSES Yamuna: Thank you! Payment of Rs 2,150 against CA No 102938475 has been received.", 0, "legit_utility"),
    ("BESCOM: Scheduled maintenance power outage in Indiranagar on Sunday 10 AM to 1 PM.", 0, "legit_utility"),
    ("Jio: Your recharge of Rs 299 (28 days, 1.5GB/day) is active. Check usage on MyJio app.", 0, "legit_telecom"),
    ("Airtel: You have used 90% of your daily 2GB data quota. Manage plan in Airtel Thanks app.", 0, "legit_telecom"),
    ("IRCTC: Ticket booked! PNR 2847192047, Train 12952 Rajdhani Exp, Coach B3 Seat 24. Journey 20-Dec.", 0, "legit_travel"),
    ("IndiGo: Web check-in is open for flight 6E-204 DEL-BOM tomorrow at 07:15 AM.", 0, "legit_travel"),
    ("UIDAI: Your Aadhaar authentication request was successful on 14-Dec-2026 at 14:20 via OTP.", 0, "legit_govt"),
    ("Income Tax India: Your ITR for AY 2026-27 has been successfully e-verified. Download acknowledgement from https://www.incometax.gov.in", 0, "legit_govt"),
    ("DigiLocker: Your Class XII marksheet has been fetched and saved in your Issued Documents.", 0, "legit_govt"),
    ("Swiggy: Your order from Sagar Ratna is on the way and will arrive in 18 minutes.", 0, "legit_delivery"),
    ("Zomato: Order delivered! Rate your food experience in the Zomato app.", 0, "legit_delivery"),
    ("BigBasket: Your morning grocery slot (7 AM - 9 AM) has been confirmed. No extra delivery fee.", 0, "legit_delivery"),
    ("MyGate: Your visitor Ramesh (Plumber) is waiting at Main Gate. Approve or deny in MyGate app.", 0, "legit_utility"),
    ("BookMyShow: 2 tickets confirmed for Screen 3, 7:00 PM show. Show QR code at cinema entry.", 0, "legit_travel"),
    ("Uber: Your trip receipt of Rs 245 from Metro Station to Office is ready in the app.", 0, "legit_travel"),
    ("Apollo Pharmacy: Your medicines are ready for pickup at Sector 18 store.", 0, "legit_utility"),
    ("EPFO: Monthly PF contribution of Rs 3,600 credited to your UAN passbook for Nov 2026.", 0, "legit_govt"),
    ("Parivahan: Driving Licence renewal application submitted. Track status on https://parivahan.gov.in", 0, "legit_govt"),
    ("Airtel Broadband: Your monthly bill is auto-debited as per standing instruction. Receipt emailed.", 0, "legit_telecom"),

    # Genuine Jobs / Internships / College / Work Emails (25 - hard negatives!)
    ("Hi Ananya, thanks for applying to our Backend Intern role. Are you free for a 45-minute technical interview on Friday?", 0, "legit_job"),
    ("Dear Candidate, your coding test on HackerRank is scheduled for Saturday 4 PM. No fee is charged at any stage.", 0, "legit_job"),
    ("TCS Campus Recruitment: Hall ticket for NQT exam is live on https://www.tcsion.com portal.", 0, "legit_job"),
    ("Infosys Springboard: Congratulations on completing the Python Foundation course! Download your free certificate.", 0, "legit_job"),
    ("Placement Office: Resume shortlisting for Summer Internship 2027 closes tomorrow at 5 PM.", 0, "legit_campus"),
    ("Hi team, please review the pull request for the payment module before the 4 PM standup.", 0, "legit_work"),
    ("Prof. Sharma: Tomorrow's Data Structures lecture is shifted to Room 204 at 10:30 AM.", 0, "legit_campus"),
    ("Library Reminder: Book 'Operating System Concepts' is due for return in 3 days.", 0, "legit_campus"),
    ("GitHub: A new SSH key was added to your account. If this was you, ignore this email.", 0, "legit_tech"),
    ("Google Calendar: Reminder - Project Demo Review today at 3:30 PM in Conference Room B.", 0, "legit_work"),
    ("Dear Student, scholarship application portal closes on 31-Dec. Apply only through the official state portal.", 0, "legit_campus"),
    ("HR Team: Welcome aboard! Please bring original degree certificates for document verification on joining day.", 0, "legit_job"),
    ("LinkedIn: 4 people viewed your profile this week. See analytics in the LinkedIn app.", 0, "legit_work"),
    ("Coursera: Your weekly learning goal is 80% complete. Keep going!", 0, "legit_campus"),
    ("NPTEL Exam Update: Admit cards for December exams are now available on the official portal.", 0, "legit_campus"),
    ("Hostel Office: Mess menu feedback form is open until Sunday evening.", 0, "legit_campus"),
    ("Hi, I'm a recruiter at a SaaS startup in Bengaluru. Would you like to chat about a full-time SDE-1 opening?", 0, "legit_job"),
    ("Zoom invite: Weekly project sync at 11:00 AM IST. Passcode shared on team Slack.", 0, "legit_work"),
    ("Fee Receipt: Semester tuition payment of Rs 45,000 confirmed by University Accounts.", 0, "legit_campus"),
    ("Hackathon Update: Team registration approved! Report at Main Auditorium by 9 AM Saturday.", 0, "legit_campus"),
    ("AWS Billing Alert: Your free-tier usage is within limits ($0.00 estimated charges).", 0, "legit_tech"),
    ("Can you share the GitHub repo link for our DBMS mini project?", 0, "legit_campus"),
    ("Appointment confirmed: Dental checkup on Monday at 5:30 PM at City Clinic.", 0, "legit_personal"),
    ("Exam Cell: End-semester timetable has been uploaded to the student noticeboard.", 0, "legit_campus"),
    ("Dear applicant, unfortunately we will not be moving forward with your application at this time.", 0, "legit_job"),

    # Everyday Personal / Family / Hinglish / Hindi Messages (35)
    ("Good morning Maa, did you take your morning medicine? Call me when free.", 0, "legit_personal"),
    ("Papa, I transferred Rs 2,000 for the groceries via UPI, check your SBI passbook.", 0, "legit_personal"),
    ("Hey, are we still meeting at Connaught Place at 6 PM today?", 0, "legit_personal"),
    ("Bhai aaj cricket khelne chalega kya shaam ko 5 baje?", 0, "legit_hinglish"),
    ("Kal college ki chhutti hai ya class hogi? Confirm kar dena.", 0, "legit_hinglish"),
    ("Mummy sham ko paneer aur tamatar lete aana market se.", 0, "legit_hinglish"),
    ("Dinner ready hai, jaldi ghar aa jao.", 0, "legit_hinglish"),
    ("Thanks a lot for helping me with the notes yesterday!", 0, "legit_personal"),
    ("Happy Birthday! Wishing you a wonderful year ahead.", 0, "legit_personal"),
    ("Train is running 20 minutes late, will reach station by 8:30 PM.", 0, "legit_personal"),
    ("Please bring an umbrella, it started raining heavily near the metro.", 0, "legit_personal"),
    ("Did you get the parcel I sent by courier yesterday? Let me know when it arrives.", 0, "legit_personal"),
    ("आज शाम को सब लोग दादी के घर डिनर के लिए आ रहे हैं।", 0, "legit_hindi"),
    ("कल सुबह 8 बजे की बस पकड़नी है, समय से तैयार रहना।", 0, "legit_hindi"),
    ("मैंने बिजली का बिल ऑनलाइन भर दिया है, चिंता मत करो।", 0, "legit_hindi"),
    ("बेटा, कॉलेज से निकलते समय मैसेज कर देना।", 0, "legit_hindi"),
    ("Bhai mere phone ki battery 5% hai, ghar pahunch ke call karta hoon.", 0, "legit_hinglish"),
    ("Let's split the restaurant bill on Splitwise tonight.", 0, "legit_personal"),
    ("Society notice: Water tank cleaning tomorrow from 11 AM to 2 PM.", 0, "legit_utility"),
    ("Doctor asked to repeat the blood test next month and bring the old report.", 0, "legit_personal"),
    ("Flight landed safely in Pune. Taking a cab to the hotel now.", 0, "legit_personal"),
    ("Can you check if the Wi-Fi router is blinking red at home?", 0, "legit_personal"),
    ("Reminder: Renew car insurance before 25th December on your insurer's official app.", 0, "legit_advisory"),
    ("School circular: Winter vacation starts from 26-Dec to 5-Jan.", 0, "legit_campus"),
    ("Happy Diwali to you and your family! Stay safe and blessed.", 0, "legit_personal"),
    ("Bhai notes PDF bhej de WhatsApp par, kal viva hai.", 0, "legit_hinglish"),
    ("Please send me Grandma's new spectacle prescription photo.", 0, "legit_personal"),
    ("Gym membership expires next week, I will renew it at the front desk.", 0, "legit_personal"),
    ("Order #1234 from local bakery is packed and ready for self-pickup.", 0, "legit_delivery"),
    ("Meeting postponed to 4:30 PM because client is in traffic.", 0, "legit_work"),
    ("आज मौसम बहुत सुहावना है, शाम को टहलने चलें?", 0, "legit_hindi"),
    ("Could you pick up my dry cleaning on your way back from work?", 0, "legit_personal"),
    ("We booked two train tickets for the weekend trip home.", 0, "legit_personal"),
    ("Don't forget to lock the balcony door before sleeping.", 0, "legit_personal"),
    ("Great presentation today! Everyone in the lab liked the demo.", 0, "legit_work"),
]


def main() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    with TEST_CSV.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.writer(fh)
        writer.writerow(["text", "label", "category"])
        for text, label, cat in HAND_WRITTEN_EXAMPLES:
            writer.writerow([text, str(label), cat])
    scam_count = sum(1 for _, lbl, _ in HAND_WRITTEN_EXAMPLES if lbl == 1)
    legit_count = sum(1 for _, lbl, _ in HAND_WRITTEN_EXAMPLES if lbl == 0)
    print(f"Wrote {len(HAND_WRITTEN_EXAMPLES)} test examples ({scam_count} scam, {legit_count} legit) to {TEST_CSV}")


if __name__ == "__main__":
    main()
