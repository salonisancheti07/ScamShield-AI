# ScamShield AI

**Think before you click.**

ScamShield AI is an explainable machine-learning web application for preliminary screening of SMS, WhatsApp text and URLs. It reports a 0–100 risk score, Low/Medium/High triage level, rule-based scam category, model-derived or heuristic evidence, uncertainty warnings and safe actions.

This project is not a guarantee of safety. A low score should always be followed by independent verification.

## Live demo

No live demo URL is claimed yet. Deployment configuration is prepared for Vercel and Render, but deployment and public hosting must be performed and observed by the project author.

## Problem statement

The Nexora AI Lab B4 challenge asks for explainable UPI, SMS, WhatsApp and phishing triage using approved datasets and honest held-out evaluation.

Implemented components include:

- UCI SMS Spam Collection SMS pipeline.
- UCI PhiUSIIL URL pipeline.
- Tranco top-domain benign URL examples.
- Duplicate and domain-grouped leakage control.
- SMS and URL baselines.
- Combined SMS TF-IDF ablation.
- Held-out and validation-selected threshold evaluation.
- Rule-based scam categories.
- REST API and responsive React interface.
- Adversarial SMS and URL tests.

## Technology

- React, Vite, React Router, Recharts, Lucide React and Tailwind CSS.
- Flask, Flask-CORS and Gunicorn.
- Scikit-learn, Pandas, NumPy and Joblib.
- Pytest and Vitest.

## Architecture

```text
React frontend
  -> Flask REST API
  -> Lazy-loaded SMS/URL Joblib artifacts
  -> SMS TF-IDF / URL lexical feature services
  -> Rule-based category and uncertainty services
```

Submitted URLs are not fetched or visited.

## Datasets

| Dataset | Official source | Executed use |
|---|---|---|
| UCI SMS Spam Collection | https://archive.ics.uci.edu/dataset/228/sms+spam+collection | 5,572 inspected rows; 4,825 ham and 747 spam |
| UCI PhiUSIIL | https://archive.ics.uci.edu/dataset/967/phiusiil+phishing+url+dataset | 235,795 raw URL rows |
| Tranco top domains | https://tranco-list.eu/ | Top 20,000 domains merged as noisy benign examples |

The UCI SMS result reports 4,825 ham and 747 spam rows in the inspected source. PhiUSIIL reports 134,850 label 1 and 100,945 label 0 rows. Tranco contains 1,000,000 domains.

Dataset download scripts record hashes and source URLs. Raw and processed datasets are excluded from Git. The small trained model artifacts, evaluation reports, and empty synthetic-data authoring template are included so the deployed app can load its models and display measured results.

See [DATA_SOURCES.md](docs/DATA_SOURCES.md), [MODEL_CARD.md](docs/MODEL_CARD.md) and [SYNTHETIC_DATA_AUTHORING_GUIDE.md](docs/SYNTHETIC_DATA_AUTHORING_GUIDE.md).

## Local setup

```powershell
py -3.12 -m venv .venv
.venv\Scripts\activate
python -m pip install -r backend\requirements.txt

cd frontend
npm ci
```

In the first terminal, start the API from the project root:

```powershell
cd "C:\Users\salon\OneDrive\Desktop\ScamShield AI"
.venv\Scripts\python.exe backend\app.py
```

In a second terminal, start the frontend:

```powershell
cd "C:\Users\salon\OneDrive\Desktop\ScamShield AI\frontend"
npm run dev
```

Frontend: `http://127.0.0.1:5173`

API health check: `http://127.0.0.1:5000/api/health`

The backend root at `http://127.0.0.1:5000/` returns a short API status message; use port `5173` for the web interface.

## Data and training

```powershell
cd "C:\Users\salon\OneDrive\Desktop\ScamShield AI"
python scripts\download_data.py --datasets all
python scripts\prepare_data.py --seed 42
python scripts\audit_leakage.py
python scripts\train_sms.py
python scripts\train_url.py
python scripts\adversarial_tests.py
python scripts\validate_synthetic.py --minimum-rows 100
```

No synthetic dataset is used for training or threshold selection.

## Actual SMS results

These are from the corrected run after removing exact and near-duplicate rows before splitting.
The retained dataset has 5,126 messages (3,588 train / 769 validation / 769 test).

| Metric | Validation | Held-out test |
|---|---:|---:|
| Selected model | Combined word+character TF-IDF logistic, C=4 | Same frozen model |
| Average precision | 98.6889% | 97.1109% |
| Trapezoidal PR-AUC | 98.6889% | 97.1109% |
| ROC-AUC | 99.7210% | 98.6241% |
| Brier score | 0.010296 | 0.012748 |

Frozen validation threshold: `0.5576525077959392`

- Validation recall: 95.745%; FPR: 0.296%.
- Frozen held-out recall: 91.489%; FPR: 0.148%.
- The 95% held-out target was not achieved.

## SMS baseline comparison

| Model | Validation average precision |
|---|---:|
| Dummy prior | 12.2237% |
| Multinomial Naive Bayes, alpha 0.1 | 97.6471% |
| Word-only logistic, C=4 | 98.0604% |
| Combined word+character logistic, C=4 | 98.6889% |

## Actual URL results

| Metric | Validation | Held-out test |
|---|---:|---:|
| Selected model | Random Forest depth 12 | Same frozen model |
| Average precision | 99.8516% | 99.7486% |
| Trapezoidal PR-AUC | 99.8516% | 99.7486% |
| ROC-AUC | 99.8006% | 99.7376% |
| Brier score | 0.006402 | 0.007148 |

Frozen validation threshold: `0.8586401130420312`

- Validation recall: 95.002%; FPR: 0.056%.
- Frozen held-out recall: 93.407%; FPR: 0.021%.
- The 95% held-out target was not achieved.

## URL baseline comparison

| Model | Validation average precision |
|---|---:|
| Dummy prior | 45.8165% |
| Logistic Regression C=0.25 | 99.8120% |
| Logistic Regression C=4 | 99.7976% |
| Random Forest depth 12 | 99.8516% |
| Random Forest depth 18 | 99.8510% |

## Data leakage prevention

- Exact duplicates and near-duplicates are removed before splitting. Conflicting-label near-duplicate groups are removed and counted in the audit.
- SMS exact and near-duplicate overlap between partitions is empty.
- URL splitting uses a registrable-domain approximation.
- URL train/validation/test domain overlap is empty.
- Exact URL train/test overlap is empty.
- Vectorizers and thresholds use training/validation only.
- The held-out test is evaluated once after model and threshold selection.

## Adversarial results

| SMS test | Recall | FPR |
|---|---:|---:|
| Clean held-out | 91.4894% | 0.1481% |
| Unicode look-alikes | 43.6170% | 0.0000% |
| Unusual spacing | 90.4255% | 0.1481% |
| Zero-width | 91.4894% | 0.2963% |
| Changed capitalization | 91.4894% | 0.1481% |
| Misspelling | 91.4894% | 0.1481% |
| Hinglish substitutions | 88.2979% | 0.1481% |

URL Unicode-look-alike recall was 93.1946% versus 93.4071% clean.

NFKC and zero-width normalization did not resolve Cyrillic homoglyphs. On the transformed SMS test, word-only recall was 35.1064% both before and after the current Unicode normalization; the word+character model reached 43.6170%. This does not establish full Unicode spoof protection.

## Synthetic evaluation status

The dataset remains pending until the project author manually creates at least 100 fictional Indian-context messages. The template and validator exist, but no synthetic messages were generated by AI or used in training or threshold selection.

## What failed

Based on actual experiments:

- The SMS frozen threshold did not achieve 95% held-out recall.
- The URL frozen threshold did not achieve 95% held-out recall.
- Unicode look-alike SMS characters caused the largest tested robustness loss.
- The project does not yet have a completed India-style synthetic dataset or an adversarial-vs-standard comparison for that dataset.
- WhatsApp-specific training data was not available.
- The initial package setup had environment and dependency-cache issues before execution.

## Limitations

- SMS data is predominantly English and not representative of every Indian context.
- A rule-based category module may mislabel unusual wording.
- The URL model is lexical, not a live safety reputation service.
- HTTPS is not treated as evidence of safety.
- Probability scores are not guaranteed calibrated fraud probabilities.
- The app may not detect newly registered domains or unseen scam language.

## GitHub / live deployment

The local Git repository is initialized on `main`; no commit or remote has been created. Follow [Publish this project to GitHub](#publish-this-project-to-github) to upload it, then use [DEPLOYMENT.md](docs/DEPLOYMENT.md) to deploy the frontend and API. Do not claim a live URL until both hosted services have been tested.

## Tests

Backend: 33 pytest tests passed.

Frontend: 3 Vitest tests passed.

Production build: Vite build succeeded.

## Deployment

See [DEPLOYMENT.md](docs/DEPLOYMENT.md). No live URL or public hosting status is claimed until deployment is actually completed.

## Publish this project to GitHub

The local Git repository has been initialized on branch `main`, but no remote repository or commit has been created.

1. On GitHub, create a **Public** repository named `scamshield-ai`. Do not add a README, license or `.gitignore` there because this project already contains them.
2. From this project folder, run:

```powershell
git add .
git status --short
```

Confirm that raw and processed datasets, `.venv`, and `node_modules` are not staged. The small trained `.joblib` artifacts and evaluation JSON reports are intentionally included for deployment.
3. Create your initial commit and push:

```powershell
git commit -m "Add ScamShield AI screening application"
git remote add origin https://github.com/YOUR_GITHUB_USERNAME/scamshield-ai.git
git push -u origin main
```

Replace `YOUR_GITHUB_USERNAME`. Git may ask you to authenticate using your configured Git Credential Manager or browser login. Never paste an access token into chat or commit it to the repository.

After pushing, connect this GitHub repository to Render and Vercel using [DEPLOYMENT.md](docs/DEPLOYMENT.md). A repository URL is not the same as a live application URL; provide the live URL only after both services deploy and the app is tested.

## AI disclosure

See [AI_USAGE.md](docs/AI_USAGE.md). AI assistance was used for implementation and documentation; the human project author remains responsible for reviewing code and manually authoring the synthetic dataset.
