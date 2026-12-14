"""Generate synthetic, clearly fake training data (English, Hindi, Hinglish) for ScamShield India.

Never contains real phone numbers, real victim data, or live malicious URLs.
All URLs use RFC 2606 / 6761 reserved `.test` domains.
"""

import csv
import random
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent / "data"
TRAIN_CSV = DATA_DIR / "synthetic_train.csv"


def _build_synthetic_rows(seed: int = 42, count_per_class: int = 600) -> list[dict[str, str]]:
    rng = random.Random(seed)

    banks = ["SBI", "HDFC Bank", "ICICI Bank", "Axis Bank", "Kotak Bank", "PNB", "Bank of Baroda"]
    upi_apps = ["Paytm", "PhonePe", "GPay", "BHIM"]
    couriers = ["India Post", "BlueDart", "Delhivery", "DTDC", "FedEx"]
    utilities = ["BSES", "Tata Power", "MSEDCL", "BESCOM", "Adani Electricity"]
    fake_domains = [
        "example-kyc-update.test",
        "secure-verify-portal.test",
        "reward-claim-desk.test",
        "parcel-customs-help.test",
        "fast-job-desk.test",
        "upi-refund-center.test",
        "bill-helpdesk-alert.test",
    ]
    fake_phones = ["+91 90000 11111", "9000022222", "+91 90000 33333", "9000044444"]
    amounts = ["499", "1,500", "2,999", "4,500", "12,000", "25,000", "50,000"]
    hours = ["2 hours", "6 hours", "12 hours", "24 hours", "tonight 9 PM"]

    scam_templates = [
        lambda: (
            f"Dear customer, your {rng.choice(banks)} account will be blocked within {rng.choice(hours)} "
            f"because your KYC is pending. Update PAN and KYC immediately at https://{rng.choice(fake_domains)}/kyc",
            "fake_kyc",
        ),
        lambda: (
            f"ALERT: Your {rng.choice(banks)} YONO/NetBanking is suspended today. "
            f"Verify OTP and card CVV at https://{rng.choice(fake_domains)}/verify to avoid freeze.",
            "fake_kyc",
        ),
        lambda: (
            f"Priya grahak, aapka {rng.choice(banks)} khata band ho jayega 24 ghante mein. "
            f"Turant KYC update karein: https://{rng.choice(fake_domains)}/update",
            "fake_kyc",
        ),
        lambda: (
            f"आपका {rng.choice(banks)} खाता बंद हो जाएगा। तुरंत केवाईसी अपडेट करें और ओटीपी भेजें: "
            f"https://{rng.choice(fake_domains)}/kyc",
            "fake_kyc",
        ),
        lambda: (
            f"Cashback refund of Rs {rng.choice(amounts)} approved on {rng.choice(upi_apps)}! "
            f"Scan this QR code or enter your UPI PIN to receive money into your account.",
            "upi_refund",
        ),
        lambda: (
            f"Wrongly sent Rs {rng.choice(amounts)} to your {rng.choice(upi_apps)}. "
            f"Approve the collect request and enter UPI PIN to refund or claim cashback.",
            "upi_refund",
        ),
        lambda: (
            f"Install AnyDesk support app and share 9-digit screen code to receive your Rs {rng.choice(amounts)} refund.",
            "remote_access",
        ),
        lambda: (
            f"Dear consumer, your {rng.choice(utilities)} electricity power will be disconnected {rng.choice(hours)} "
            f"because previous month bill was not updated. Call electricity officer {rng.choice(fake_phones)} immediately.",
            "utility_threat",
        ),
        lambda: (
            f"बिजली बिल अपडेट न होने के कारण आज रात आपका बिजली कनेक्शन काट दिया जाएगा। तुरंत संपर्क करें {rng.choice(fake_phones)}.",
            "utility_threat",
        ),
        lambda: (
            f"{rng.choice(couriers)}: Your parcel is held at customs due to incomplete address. "
            f"Pay redelivery fee Rs {rng.choice(amounts)} at https://{rng.choice(fake_domains)}/parcel",
            "delivery_customs",
        ),
        lambda: (
            f"URGENT from {rng.choice(couriers)}: Illegal items found in your parcel. "
            f"Stay on Skype video call for digital arrest investigation with CBI / Narcotics officer.",
            "authority_impersonation",
        ),
        lambda: (
            "TRAI Final Notice: Your mobile number will be disconnected in 2 hours due to illegal SIM misuse. "
            "Press 9 or join video call investigation with cyber police.",
            "authority_impersonation",
        ),
        lambda: (
            f"Work from home part-time job! Earn Rs {rng.choice(amounts)} per day by liking YouTube videos and "
            f"Google Map reviews. No interview, direct joining. Message HR on Telegram @hr_task_fake.",
            "job_internship",
        ),
        lambda: (
            f"Congratulations! Selected for remote internship with Rs {rng.choice(amounts)} stipend. "
            f"Pay refundable registration fee and training kit fee Rs 999 to get offer letter.",
            "job_internship",
        ),
        lambda: (
            f"VIP stock trading group: Guaranteed 100% daily profit and double your money in 7 days! "
            f"Join WhatsApp VIP institutional account link: https://{rng.choice(fake_domains)}/vip",
            "investment_scam",
        ),
        lambda: (
            f"Congratulations! You won KBC lottery Rs 25 lakh! Pay processing fee Rs {rng.choice(amounts)} "
            f"to claim prize at https://{rng.choice(fake_domains)}/claim",
            "prize_lottery",
        ),
        lambda: (
            "स्क्रीन शेयर करके ओटीपी बताएं तभी आपका रिफंड प्रोसेस होगा।",
            "remote_access",
        ),
        lambda: (
            f"Friend emergency: Need Rs {rng.choice(amounts)} urgently for hospital bill, my UPI is down, will return tomorrow.",
            "emotional_scam",
        ),
        lambda: (
            f"Court summons issued! Pay legal settlement Rs {rng.choice(amounts)} today to avoid arrest warrant.",
            "authority_impersonation",
        ),
    ]

    official_domains = [
        "https://www.indiapost.gov.in",
        "https://www.incometax.gov.in",
        "https://www.irctc.co.in",
        "https://parivahan.gov.in",
        "https://uidai.gov.in",
    ]

    legit_templates = [
        lambda: (
            f"OTP for online purchase of Rs {rng.choice(amounts)} on {rng.choice(banks)} Card XX{rng.randint(1000,9999)} "
            f"is {rng.randint(100000,999999)}. Valid for 5 minutes. Never share this OTP with anyone.",
            "legit_otp",
        ),
        lambda: (
            f"Your {rng.choice(banks)} A/c XX{rng.randint(1000,9999)} is debited by Rs {rng.choice(amounts)} "
            f"via UPI on 14-Dec. Available balance is Rs {rng.randint(2000,50000)}. If not done by you, call toll-free on your card.",
            "legit_txn",
        ),
        lambda: (
            f"Dear Customer, {rng.choice(banks)} never asks for OTP, UPI PIN, CVV or passwords over call/SMS. "
            f"Keep your banking credentials confidential.",
            "legit_advisory",
        ),
        lambda: (
            "Public Awareness: Never scan a QR code or enter your UPI PIN to receive money or cashback. "
            "Report cyber fraud immediately at 1930.",
            "legit_advisory",
        ),
        lambda: (
            f"Your {rng.choice(couriers)} shipment AWB{rng.randint(100000,999999)} is out for delivery today. "
            f"Share delivery confirmation code {rng.randint(1000,9999)} with the delivery partner only when handed the package.",
            "legit_delivery",
        ),
        lambda: (
            f"India Post / Courier Update: Article EQ{rng.randint(100000,999999)}IN dispatched. "
            f"Track status on {rng.choice(official_domains)}",
            "legit_govt_or_delivery",
        ),
        lambda: (
            f"Thank you for paying your {rng.choice(utilities)} electricity bill of Rs {rng.choice(amounts)}. "
            f"Payment reference #TXN{rng.randint(10000,99999)} has been updated in your account.",
            "legit_utility",
        ),
        lambda: (
            "मैंने आज सुबह बिजली का बिल और पानी का बिल ऑनलाइन भर दिया है।",
            "legit_hindi",
        ),
        lambda: (
            "शाम को घर आते समय सब्जी और दूध ले आना, सब लोग साथ खाना खाएंगे।",
            "legit_hindi",
        ),
        lambda: (
            "कल सुबह ट्रेन से पहुंच जाऊंगा, स्टेशन पर मिलना।",
            "legit_hindi",
        ),
        lambda: (
            "Hi! We shortlisted your resume for the Summer Software Intern interview round. "
            "Your technical interview is scheduled on Thursday at 11 AM via Google Meet. No fees apply.",
            "legit_job",
        ),
        lambda: (
            f"Reminder: Your annual KYC review is due next month. You can complete it at your nearest {rng.choice(banks)} branch "
            f"or inside the official mobile banking app under Profile > KYC.",
            "legit_kyc_reminder",
        ),
        lambda: (
            "Hey Mom, I reached college safely. Let's talk after 7 PM once evening lab finishes.",
            "legit_personal",
        ),
        lambda: (
            "Happy Birthday and festive wishes to you and your family! Stay safe and have a great day.",
            "legit_personal",
        ),
        lambda: (
            "Bhai kal subah 9 baje assignment submit karna hai, notes WhatsApp pe bhej dena please.",
            "legit_hinglish",
        ),
        lambda: (
            f"आपका ओटीपी {rng.randint(100000,999999)} है। सुरक्षा के लिए यह ओटीपी किसी के साथ शेयर न करें।",
            "legit_hindi",
        ),
        lambda: (
            f"Your {rng.choice(upi_apps)} payment of Rs {rng.choice(amounts)} to Metro Dairy was successful. "
            f"UPI Ref {rng.randint(100000000,999999999)}.",
            "legit_upi",
        ),
        lambda: (
            "College Placement Cell Notice: Campus drive for final-year students on Friday 10 AM in Auditorium. "
            "Carry two copies of your resume and college ID card.",
            "legit_campus",
        ),
        lambda: (
            "School / University Circular: Winter break and exam timetable uploaded on student portal.",
            "legit_campus",
        ),
        lambda: (
            "Your Airtel/Jio recharge plan of Rs 299 is active for 28 days. Check balance in official app.",
            "legit_telecom",
        ),
    ]

    rows: list[dict[str, str]] = []
    for _ in range(count_per_class):
        txt, cat = rng.choice(scam_templates)()
        rows.append({"text": txt, "label": "1", "category": cat})
    for _ in range(count_per_class):
        txt, cat = rng.choice(legit_templates)()
        rows.append({"text": txt, "label": "0", "category": cat})

    rng.shuffle(rows)
    return rows


def main() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    rows = _build_synthetic_rows()
    with TRAIN_CSV.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=["text", "label", "category"])
        writer.writeheader()
        writer.writerows(rows)
    print(f"Wrote {len(rows)} synthetic training rows to {TRAIN_CSV}")


if __name__ == "__main__":
    main()
