# Requirements Traceability Checklist

Status values: **Not started**, **In progress**, **Implemented**, **Verified**, **Deferred**.

| Requirement area | Evidence or implementation target | Phase | Status |
|---|---|---|---|
| UCI SMS Spam Collection | `scripts/download_data.py`, `scripts/prepare_data.py` | 1-4 | Implemented |
| UCI PhiUSIIL URL dataset | `scripts/download_data.py`, `scripts/prepare_data.py` | 1-5 | Implemented |
| Tranco benign domains | `scripts/download_data.py`, `scripts/prepare_data.py` | 1-5 | Implemented |
| 100+ India-style synthetic messages | `backend/data/synthetic/india_synthetic_template.csv`, authoring guide | 2 | In progress |
| Duplicate and leakage controls | near-duplicate grouping, domain splitting, overlap audit | 3 | Verified |
| SMS baselines and final model | dummy, multinomial NB, logistic regression with word+char TF-IDF | 4 | Implemented |
| URL baselines and final model | dummy, logistic regression, random forest on lexical features | 5 | Implemented |
| Validation-only thresholds | `scripts/train_sms.py`, `scripts/train_url.py` | 6 | Verified |
| PR-AUC/FPR at 95% recall | report JSON and dashboard | 6 | Verified |
| Adversarial tests | `scripts/adversarial_tests.py` | 6 | Implemented |
| Explainable SMS and URL results | `backend/ml/explanations.py`, real model attribution | 8 | Implemented |
| Rule-based scam categorization | `backend/ml/categorization.py` | 7-8 | Implemented |
| REST API | `backend/app.py`, `backend/routes/*.py` | 7 | Implemented |
| React pages and responsive UI | `frontend/src/pages/*.jsx`, shared components | 8 | Implemented |
| Offline metrics dashboard | backend reports and frontend performance page | 8 | Implemented |
| Limitations/model card | frontend limitations page and `docs/MODEL_CARD.md` | 8 | Implemented |
| Tests | `backend/tests/*`, frontend tests | 9 | Verified |
| Deployment | Vercel config, Render config, environment examples | 10 | Implemented |
| Honest README and what failed | README with measured results only | 10 | Implemented |
| AI-use disclosure | `docs/AI_USAGE.md` | 10 | Implemented |

## Mandatory No-Fabrication Rule

No metric, dataset size, test count, baseline result, deployment URL, screenshot, or success state may be written until it is produced by an executed script or observed in the running application.
