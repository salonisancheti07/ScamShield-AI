# Phase 3 SMS Model Results

## Executed training

The corrected training run used the 3,588-row training split after duplicate removal. Hyperparameters were selected using only the 769-row validation split. The 769-row held-out test split was evaluated only after model and threshold selection.

The final selected model is `combined_lr_c_4.0`: logistic regression with class-weight balancing over combined word and character TF-IDF features.

## Baseline and ablation comparison

| Model | Validation average precision | Validation trapezoidal PR-AUC | Validation ROC-AUC | Validation Brier score |
|---|---:|---:|---:|---:|
| Dummy prior | 0.122237 | 0.122237 | 0.500000 | 0.107295 |
| Multinomial NB, alpha 0.1 | 0.976471 | 0.976471 | 0.993144 | 0.011240 |
| Word Logistic Regression, C=4 | 0.980604 | 0.980604 | 0.995288 | 0.018761 |
| Combined word+character Logistic Regression, C=4 | 0.986889 | 0.986889 | 0.997210 | 0.010296 |

The combined model outperformed the word-only `C=4` model on validation average precision by 0.005356.

## Validation operating point

- Frozen threshold: `0.5576525077959392`
- Validation recall: 95.745%
- Validation precision: 97.826%
- Validation FPR: 0.296%
- Validation FNR: 4.255%
- Confusion matrix: TN 673, FP 2, FN 4, TP 90

## Frozen held-out test result

- Average precision: 0.971109
- Trapezoidal PR-AUC: 0.971109
- ROC-AUC: 0.986241
- Brier score: 0.012748
- Test recall: 91.489%
- Test precision: 98.851%
- Test FPR: 0.148%
- Test FNR: 8.511%
- Confusion matrix: TN 674, FP 1, FN 8, TP 86

The held-out recall is below the 95% target. The threshold was not changed after test evaluation.

## Artifact

- Saved model: 921,890 bytes.
- Saved report: `backend/reports/sms_metrics.json`.
- Model and threshold load successfully with Joblib.
