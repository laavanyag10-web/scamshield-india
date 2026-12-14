"""Tests for text normalization, offset mapping, and YAML rule engine."""

from app.analysis.rules import evaluate_rules
from app.core.text_normalize import normalize_text


def test_normalize_preserves_exact_original_offsets_with_obfuscation() -> None:
    text = "Urgent: your K\u200b Y C is pending, share 0TP now"
    norm = normalize_text(text)

    assert "kyc" in norm.normalized
    assert "otp" in norm.deobfuscated

    matches = evaluate_rules(norm)
    matched_ids = {m.rule.id for m in matches}
    assert "fake_kyc_pan_update" in matched_ids
    assert "credential_otp_pin_cvv" in matched_ids

    for match in matches:
        for start, end in match.spans:
            snippet = text[start:end]
            assert len(snippet) > 0
            assert 0 <= start < end <= len(text)


def test_rule_categories_cover_indian_scam_types() -> None:
    cases = [
        (
            "Dear customer your SBI account will be blocked within 24 hours. Update KYC.",
            {"urgency_account_block", "fake_kyc_pan_update"},
        ),
        (
            "Your electricity power will be disconnected tonight 9 PM. Call +919876543210.",
            {"utility_disconnection_threat", "sender_personal_number_support"},
        ),
        (
            "India Post parcel is held at customs due to incomplete address. Pay redelivery fee.",
            {"delivery_customs_parcel", "payment_fee_or_deposit"},
        ),
        (
            "CBI officer warning: you are under digital arrest on video call investigation.",
            {"authority_digital_arrest"},
        ),
        (
            "Work from home job! Like and subscribe YouTube task, earn Rs 5000 per day. Join Telegram.",
            {"job_internship_red_flags"},
        ),
        (
            "Scan QR code to receive refund of Rs 2500 via UPI.",
            {"payment_upi_receive_trick"},
        ),
        (
            "Install AnyDesk and share screen to verify your refund.",
            {"credential_remote_access"},
        ),
        (
            "आपका खाता बंद हो जाएगा, तुरंत केवाईसी अपडेट करें और ओटीपी भेजें।",
            {"urgency_account_block", "fake_kyc_pan_update", "credential_otp_pin_cvv"},
        ),
    ]

    for message, expected_ids in cases:
        matches = evaluate_rules(normalize_text(message))
        got_ids = {m.rule.id for m in matches}
        assert expected_ids.issubset(got_ids), f"Missing {expected_ids - got_ids} for: {message}"


def test_legitimate_bank_otp_triggers_negative_weight_signal() -> None:
    msg = (
        "OTP for transaction of Rs 450 on HDFC Bank Card XX1234 is 839201. "
        "Valid for 5 minutes. Never share this OTP with anyone."
    )
    matches = evaluate_rules(normalize_text(msg))
    got_ids = {m.rule.id for m in matches}
    assert "legit_never_share_otp_notice" in got_ids
    assert "credential_otp_pin_cvv" not in got_ids
