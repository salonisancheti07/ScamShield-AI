# Phase 4 URL Model Results

## Executed data

- Training URLs: 175,400
- Validation URLs: 42,668
- Held-out test URLs: 36,952
- Features: only raw-URL lexical features
- No submitted URL is fetched or visited.

The URL preparation also added top Tranco domains as benign examples, excluding registrable domains that appeared among PhiUSIIL phishing-labelled rows.

## Validation comparison

| Model | Average precision | Trapezoidal PR-AUC | ROC-AUC | Brier |
|---|---:|---:|---:|---:|
| Dummy prior | 0.458165 | 0.458165 | 0.500000 | 0.253779 |
| Logistic Regression, C=0.25 | 0.998120 | 0.998120 | 0.997413 | 0.004768 |
| Logistic Regression, C=1 | 0.998030 | 0.998030 | 0.997232 | 0.004530 |
| Logistic Regression, C=4 | 0.997976 | 0.997976 | 0.997101 | 0.004472 |
| Random Forest, depth=12 | 0.998516 | 0.998516 | 0.998006 | 0.006402 |
| Random Forest, depth=18 | 0.998510 | 0.998510 | 0.997996 | 0.004696 |

The selected model was Random Forest with depth 12 because it had the highest validation average precision.

## Validation operating point

- Frozen threshold: `0.8586401130420312`
- Recall: `95.0023%`
- Precision: `99.9301%`
- FPR: `0.0562%`
- FNR: `4.9977%`
- Confusion matrix: TN 23,106; FP 13; FN 977; TP 18,572

## Held-out test result

- Average precision: `0.997486`
- Trapezoidal PR-AUC: `0.997486`
- ROC-AUC: `0.997376`
- Brier score: `0.007148`
- Recall at frozen threshold: `93.4071%`
- Precision: `99.9608%`
- FPR: `0.0215%`
- FNR: `6.5929%`
- Confusion matrix: TN 23,296; FP 5; FN 900; TP 12,751

The held-out threshold result is below 95% recall. The threshold was not changed after test evaluation.

## Artifact

- [URL model](/C:/Users/salon/OneDrive/Desktop/ScamShield%20AI/backend/models/url.joblib)
- [URL metrics](/C:/Users/salon/OneDrive/Desktop/ScamShield%20AI/backend/reports/url_metrics.json)
