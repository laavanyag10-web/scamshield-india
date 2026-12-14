"""Unit tests for URL extraction, defanging, structural checks, and lookalike detection."""

from app.analysis.lookalike import detect_lookalike
from app.analysis.url_analysis import analyze_url_structure
from app.analysis.url_extract import defang_url, extract_urls


def test_extract_urls_handles_obfuscated_and_bare_links() -> None:
    text = (
        "Verify now at hxxps://hdfc-kyc-update[.]test/login or "
        "visit example-portal.test/verify and avoid http://192.168.1.50/pay"
    )
    urls = extract_urls(text)
    hosts = {u.host for u in urls}

    assert "hdfc-kyc-update.test" in hosts
    assert "example-portal.test" in hosts
    assert "192.168.1.50" in hosts

    for u in urls:
        assert u.display_url.startswith(("hxxp://", "hxxps://"))
        assert "[.]" in u.display_url


def test_defang_url_never_clickable() -> None:
    assert defang_url("https://example.test/abc?x=1") == "hxxps://example[.]test/abc?x=1"
    assert defang_url("http://sub.domain.test") == "hxxp://sub[.]domain[.]test"


def test_extract_urls_ignores_currency_and_emails() -> None:
    text = "Debited Rs.500 and Rs. 2.50 cashback; email support@example.test for details."
    urls = extract_urls(text)
    assert urls == []


def test_lookalike_positive_and_negative_cases() -> None:
    # Positives: typosquat, substitution, embedded brand, subdomain impersonation
    positives = [
        ("https://amaz0n-support.test/login", "Amazon"),
        ("https://hdfcbamk.test/kyc", "HDFC Bank"),
        ("https://sbi-kyc-update.xyz/verify", "State Bank of India (SBI)"),
        ("https://sbi.co.in.verify-login.test/auth", "State Bank of India (SBI)"),
        ("https://paytrn-cashback.test/claim", "Paytm"),
    ]
    for raw_url, expected_brand in positives:
        extracted = extract_urls(raw_url)
        assert len(extracted) == 1
        res = detect_lookalike(extracted[0])
        assert res.is_official_brand_domain is False
        assert res.lookalike_of == expected_brand, f"Failed for {raw_url}: got {res}"

    # Negatives: official brand domains and unrelated legitimate domains
    official = [
        "https://netbanking.hdfcbank.com/netbanking",
        "https://www.onlinesbi.sbi/personal",
        "https://www.amazon.in/orders",
        "https://cybercrime.gov.in/",
        "https://www.indiapost.gov.in/",
    ]
    for raw_url in official:
        extracted = extract_urls(raw_url)
        assert len(extracted) == 1
        res = detect_lookalike(extracted[0])
        assert res.is_official_brand_domain is True
        assert res.lookalike_of is None

    unrelated_legit = [
        "https://github.com/fastapi/fastapi",
        "https://en.wikipedia.org/wiki/India",
        "https://example.org/docs",
    ]
    for raw_url in unrelated_legit:
        extracted = extract_urls(raw_url)
        assert len(extracted) == 1
        res = detect_lookalike(extracted[0])
        assert res.is_official_brand_domain is False
        assert res.lookalike_of is None


def test_structural_url_signals() -> None:
    urls = extract_urls("http://user@192.168.10.5/a-very-long-path" + "x" * 80)
    assert len(urls) == 1
    res = analyze_url_structure(urls[0], message_mentions_bank_or_govt=True)
    joined = " ".join(res.signals).lower()
    assert "ip address" in joined
    assert "'@'" in joined
    assert "unencrypted http" in joined
    assert "long url" in joined

    short_urls = extract_urls("https://bit.ly/3fakeLink")
    assert len(short_urls) == 1
    short_res = analyze_url_structure(short_urls[0])
    assert any("shortener" in s.lower() for s in short_res.signals)
