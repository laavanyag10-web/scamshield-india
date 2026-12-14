"""Evaluate the trained ML classifier on the separate held-out test set and write docs/evaluation.md."""

from pathlib import Path

import joblib
import pandas as pd
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
)

ML_DIR = Path(__file__).resolve().parent
BACKEND_DIR = ML_DIR.parent
REPO_ROOT = BACKEND_DIR.parent
TEST_CSV = ML_DIR / "data" / "test_set.csv"
ARTIFACT_PATH = ML_DIR / "artifacts" / "scam_classifier.joblib"
EVAL_DOC_PATH = REPO_ROOT / "docs" / "evaluation.md"


def evaluate_model(
    model_path: Path = ARTIFACT_PATH,
    test_path: Path = TEST_CSV,
    report_path: Path = EVAL_DOC_PATH,
) -> dict[str, float | int]:
    """Compute metrics on held-out test_set.csv and write docs/evaluation.md."""
    model = joblib.load(model_path)
    df = pd.read_csv(test_path)
    texts = df["text"].astype(str).tolist()
    y_true = df["label"].astype(int).tolist()
    categories = df["category"].astype(str).tolist()

    y_prob = model.predict_proba(texts)[:, 1]
    y_pred = [1 if p >= 0.5 else 0 for p in y_prob]

    precision = float(precision_score(y_true, y_pred, zero_division=0))
    recall = float(recall_score(y_true, y_pred, zero_division=0))
    f1 = float(f1_score(y_true, y_pred, zero_division=0))
    accuracy = float(accuracy_score(y_true, y_pred))
    tn, fp, fn, tp = [int(v) for v in confusion_matrix(y_true, y_pred).ravel()]

    false_positives: list[tuple[float, str, str]] = []
    false_negatives: list[tuple[float, str, str]] = []
    for txt, yt, yp, prob, cat in zip(texts, y_true, y_pred, y_prob, categories, strict=True):
        if yt == 0 and yp == 1:
            false_positives.append((float(prob), cat, txt))
        elif yt == 1 and yp == 0:
            false_negatives.append((float(prob), cat, txt))

    false_positives.sort(key=lambda x: x[0], reverse=True)
    false_negatives.sort(key=lambda x: x[0])

    fp_lines = (
        "\n".join(
            f"- `(p={p:.2f}, {cat})` {txt[:140]}"
            for p, cat, txt in false_positives[:5]
        )
        or "- None on this test split."
    )
    fn_lines = (
        "\n".join(
            f"- `(p={p:.2f}, {cat})` {txt[:140]}"
            for p, cat, txt in false_negatives[:5]
        )
        or "- None on this test split."
    )

    doc_content = f"""# ML Classifier Evaluation

> **Note:** Evaluation is performed strictly on the separate, hand-written held-out dataset (`backend/ml/data/test_set.csv`), which is never used during training.

## Model & Dataset Summary

- **Model:** TF-IDF (`word` 1–2 n-grams + `char_wb` 3–5 n-grams) + Logistic Regression (`class_weight="balanced"`)
- **Training set:** Synthetic templates (`backend/ml/data/synthetic_train.csv`, 1,200 balanced messages across English, Hindi, and Hinglish using `.test` domains)
- **Held-out test set:** {len(y_true)} hand-written messages ({sum(y_true)} scams, {len(y_true) - sum(y_true)} legitimate including hard negatives)

## Metrics (Held-Out Test Set)

| Metric | Score |
|---|---:|
| **Precision** | {precision:.4f} ({precision * 100:.1f}%) |
| **Recall** | {recall:.4f} ({recall * 100:.1f}%) |
| **F1 Score** | {f1:.4f} ({f1 * 100:.1f}%) |
| **Accuracy** | {accuracy:.4f} ({accuracy * 100:.1f}%) |

## Confusion Matrix

| Actual \\ Predicted | Legitimate (0) | Scam (1) |
|---|---:|---:|
| **Legitimate (0)** | {tn} (TN) | {fp} (FP) |
| **Scam (1)** | {fn} (FN) | {tp} (TP) |

## Error Analysis (Where It Fails)

### Top False Positives (Legitimate flagged by ML)
{fp_lines}

### Top False Negatives (Scams missed by ML)
{fn_lines}

## Honest Limitations

1. **Synthetic training distribution:** The training corpus is generated from curated templates rather than live production SMS/WhatsApp logs (for privacy and safety reasons). Novel slang, regional languages beyond Hindi/Hinglish/English, or unseen phrasing can shift accuracy.
2. **Short messages & hard negatives:** Legitimate bank reminders that mention "KYC" or "re-KYC" without links share vocabulary with fake KYC scams; this is why ScamShield India **never** lets the ML probability alone decide a verdict—the rule engine's negative weights ("Never share OTP", official domains, absence of links) balance out false positives.
3. **Subtle social engineering without keywords:** Conversational impersonation (e.g., someone pretending to be a relative in an emergency) without links or classic scam tokens may score lower on ML alone.
"""
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(doc_content, encoding="utf-8")

    metrics: dict[str, float | int] = {
        "total": len(y_true),
        "precision": precision,
        "recall": recall,
        "f1": f1,
        "accuracy": accuracy,
        "tp": tp,
        "fp": fp,
        "tn": tn,
        "fn": fn,
    }
    print(f"Evaluation complete: Precision={precision:.3f}, Recall={recall:.3f}, F1={f1:.3f}, TP={tp}, FP={fp}, TN={tn}, FN={fn}")
    return metrics


if __name__ == "__main__":
    evaluate_model()
