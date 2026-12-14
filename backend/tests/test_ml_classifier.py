"""Tests for ML classifier loading, inference, fallback when missing, and evaluation script."""

from pathlib import Path

from ml.evaluate import evaluate_model

from app.analysis.ml_classifier import ScamMLClassifier
from app.config import BACKEND_ROOT


def test_ml_model_loads_and_predicts() -> None:
    artifact = BACKEND_ROOT / "ml" / "artifacts" / "scam_classifier.joblib"
    clf = ScamMLClassifier.load_from_path(artifact)
    assert clf.is_loaded is True

    scam_pred = clf.predict(
        "URGENT: Your SBI account will be blocked in 24 hours! Update KYC at https://sbi-kyc.test"
    )
    legit_pred = clf.predict(
        "OTP for transaction of Rs 500 on HDFC Bank Card XX1234 is 192837. Never share OTP with anyone."
    )
    assert scam_pred.available is True
    assert scam_pred.scam_probability is not None and scam_pred.scam_probability > 0.65
    assert legit_pred.available is True
    assert legit_pred.scam_probability is not None and legit_pred.scam_probability < 0.35


def test_ml_classifier_missing_model_graceful_fallback(tmp_path: Path) -> None:
    clf = ScamMLClassifier.load_from_path(tmp_path / "does_not_exist.joblib")
    assert clf.is_loaded is False
    pred = clf.predict("Some suspicious message")
    assert pred.available is False
    assert pred.scam_probability is None
    assert pred.skip_reason is not None


def test_evaluate_script_runs_and_writes_report(tmp_path: Path) -> None:
    out_doc = tmp_path / "eval.md"
    metrics = evaluate_model(report_path=out_doc)
    assert out_doc.is_file()
    content = out_doc.read_text(encoding="utf-8")
    assert "Confusion Matrix" in content
    assert "Precision" in content
    assert float(metrics["precision"]) >= 0.80
    assert float(metrics["recall"]) >= 0.80
