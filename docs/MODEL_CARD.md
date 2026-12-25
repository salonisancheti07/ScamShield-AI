# ScamShield AI Model Card

## Intended use

Preliminary screening of SMS, WhatsApp text and URLs for potentially fraudulent or phishing content.

## Out-of-scope use

- Standalone fraud determinations.
- Evidence for legal or criminal investigations.
- Guaranteed safety decisions.
- Use as a substitute for advice from a bank or official carrier.

## SMS model

- Training dataset: UCI SMS Spam Collection.
- Exact and near duplicates removed before splitting; 5,126 unique/near-unique rows retained.
- 3,588 training rows, 769 validation rows and 769 held-out test rows.
- Candidate: logistic regression over combined word and character TF-IDF features.
- Selected: `combined_lr_c_4.0`.
- Validation average precision: 0.986889.
- Frozen validation-selected threshold: 0.5576525077959392.
- Held-out test recall: 91.4894%; held-out FPR: 0.1481%.

## WhatsApp

WhatsApp is an application of the SMS model. No WhatsApp-specific labelled training data was available.

## URL model

- Dataset: UCI PhiUSIIL URL rows and top Tranco domains.
- 175,400 domain-grouped training rows and 42,668 validation rows.
- Features: raw URL lexical features only.
- Selected: Random Forest with depth 12.
- Validation average precision: 0.998516.
- Frozen validation-selected threshold: 0.8586401130420312.
- Held-out test recall: 93.4071%; held-out FPR: 0.02146%.

## Explainability

SMS explanations are calculated from actual TF-IDF weights and fitted logistic-regression coefficients. URL lexical indicators are separate heuristic indicators. Random-Forest global importances, if shown, describe the model generally and must not be described as per-URL explanations.

## Categorization

Scam categories use transparent keyword and context rules. This is not a trained multiclass classifier.

## Risk and uncertainty

Risk scores are model-probability-derived percentages. SMS and URL components are conservatively combined with a maximum-probability rule. This combined value is not represented as a calibrated fraud probability.

Borderline scores are marked for review. Low risk is not a guarantee of safety.

## Adversarial results

- Unicode look-alike SMS recall after corrected deduplicated rerun: 43.6170%.
- Misspelling SMS recall: 91.4894%.
- Hinglish SMS recall: 88.2979%.
- Unicode look-alike URL recall: 93.1946%.

## Dataset limitations

- UCI SMS data is predominantly English and may not represent Indian communication patterns.
- Tranco popularity is noisy and top-ranked domains can be compromised.
- The India-style synthetic dataset was not authored and is pending.
- Unicode, misspelling and Hinglish robustness are only partially evaluated.

## Privacy

The application does not store submitted text and does not log private message content. Avoid entering real credentials or personal data.
