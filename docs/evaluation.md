# ML Classifier Evaluation

> **Note:** Evaluation is performed strictly on the separate, hand-written held-out dataset (`backend/ml/data/test_set.csv`), which is never used during training.

## Model & Dataset Summary

- **Model:** TF-IDF (`word` 1–2 n-grams + `char_wb` 3–5 n-grams) + Logistic Regression (`class_weight="balanced"`)
- **Training set:** Synthetic templates (`backend/ml/data/synthetic_train.csv`, 1,200 balanced messages across English, Hindi, and Hinglish using `.test` domains)
- **Held-out test set:** 220 hand-written messages (110 scams, 110 legitimate including hard negatives)

## Metrics (Held-Out Test Set)

| Metric | Score |
|---|---:|
| **Precision** | 0.9505 (95.0%) |
| **Recall** | 0.8727 (87.3%) |
| **F1 Score** | 0.9099 (91.0%) |
| **Accuracy** | 0.9136 (91.4%) |

## Confusion Matrix

| Actual \ Predicted | Legitimate (0) | Scam (1) |
|---|---:|---:|
| **Legitimate (0)** | 105 (TN) | 5 (FP) |
| **Scam (1)** | 14 (FN) | 96 (TP) |

## Honest Limitations

1. **Synthetic training distribution:** The training corpus is generated from curated templates rather than live production SMS/WhatsApp logs (for privacy and safety reasons). Novel slang, regional languages beyond Hindi/Hinglish/English, or unseen phrasing can shift accuracy.
2. **Short messages & hard negatives:** Legitimate bank reminders that mention "KYC" or "re-KYC" without links share vocabulary with fake KYC scams; this is why ScamShield India **never** lets the ML probability alone decide a verdict—the rule engine's negative weights ("Never share OTP", official domains, absence of links) balance out false positives.
3. **Subtle social engineering without keywords:** Conversational impersonation (e.g., someone pretending to be a relative in an emergency) without links or classic scam tokens may score lower on ML alone.
