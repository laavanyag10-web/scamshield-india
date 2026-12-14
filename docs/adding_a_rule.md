# Adding a New Scam Rule in Under 10 Minutes

All pattern rules live in `backend/app/analysis/rules.yaml`—no Python changes are required for standard text patterns.

## Steps

1. Open [`backend/app/analysis/rules.yaml`](../backend/app/analysis/rules.yaml).
2. Add a new entry under `rules:`:

```yaml
  - id: my_new_scam_rule
    category: payment_request   # e.g., urgency_threat, fake_kyc, job_internship_scam
    weight: 24                  # positive = scam risk; negative = legitimacy signal
    severity: high              # low | medium | high | critical | positive
    title: "Short plain-language title shown to the user"
    explanation: "1-2 sentences explaining why this tactic is risky."
    advice: "Clear action the user should take instead."
    patterns:
      - '\b(?:sample\s+scam\s+phrase)\b'
```

3. **Regex safety checklist:**
   - Avoid nested quantifiers like `(a+)+` or `.*.*` to prevent catastrophic backtracking (ReDoS).
   - Keep bounded gaps such as `[^.!?\n]{0,40}` instead of unbounded `.*`.
   - Remember that input text is lowercased and obfuscation-normalized (including Devanagari support) before matching.
4. Add a positive and negative test case in `backend/tests/test_text_analysis.py`.
5. Run the test suite:
   ```bash
   cd backend
   pytest tests/test_text_analysis.py
   ```
