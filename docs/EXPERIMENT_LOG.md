# Experiment Log

## Phase 3 - SMS model training

- **Date:** 2026-12-21
- **Initial run:** 3,902 training, 843 validation, 827 test rows, duplicates were grouped but not removed.
- **Corrected run after review:** Removed 415 normalized exact duplicates and 31 additional near-duplicate rows before splitting; retained 5,126 messages: 3,588 train, 769 validation, 769 held-out test.
- **Baselines:** Dummy prior; Multinomial Naive Bayes.
- **Ablations:** Word-only Logistic Regression at C 0.25, 1.0, and 4.0.
- **Candidate:** Combined word and character TF-IDF Logistic Regression at C 0.25, 1.0, and 4.0.
- **Selection:** Highest validation average precision.
- **Selected:** Combined word+character Logistic Regression, C=4.
- **Corrected validation average precision:** 0.986889.
- **Frozen threshold:** 0.5576525077959392.
- **Validation recall:** 95.745%; validation FPR: 0.296%.
- **Held-out test recall:** 91.489%; held-out test FPR: 0.148%.
- **Observation:** The model passes the validation 95%-recall operating rule but does not preserve it on the held-out test.
- **Model size:** 921,890 bytes.
- **Status:** Executed; no test-label threshold adjustment was made.

## Phase 5 - Categorization and REST API

- **Date:** 2026-12-21
- **Implemented:** Transparent category rules, risk scoring, combined text/URL triage, live Flask routes.
- **Tests:** 23 backend tests passed.
- **Live probes:** Health, SMS, and URL endpoints returned HTTP JSON responses.
- **SMS explanation:** Real TF-IDF/logistic feature contributions.
- **URL explanation:** Per-URL lexical indicators plus separately labelled model-wide importance scope.
- **Privacy:** Submitted content was not logged or stored.
- **Network behavior:** The live URL probe did not fetch or open the submitted URL.

## Phase 4 - URL model training

- **Date:** 2026-12-21
- **Training data:** 175,400 domain-grouped URL rows, including top Tranco benign domains.
- **Validation data:** 42,668 rows.
- **Held-out test data:** 36,952 rows.
- **Baselines:** Dummy prior and Logistic Regression.
- **Final candidates:** Random Forest depth 12 and 18.
- **Selected:** Random Forest depth 12, highest validation average precision.
- **Validation average precision:** 0.998516.
- **Frozen threshold:** 0.8586401130420312.
- **Validation recall:** 95.002%; validation FPR: 0.056%.
- **Held-out test recall:** 93.407%; held-out test FPR: 0.021%.
- **Observation:** The frozen validation threshold missed the 95% target on held-out URL data.
- **Status:** Executed; no test-label threshold adjustment was made.

## Phase 7 - Adversarial evaluation

- **Date:** 2026-12-25
- **Clean SMS recall after duplicate removal:** 91.4894%; PR-AUC: 97.1109%.
- **Unicode look-alike recall:** 43.6170%; PR-AUC: 94.0291%.
- **Misspelling recall:** 91.4894%.
- **Hinglish substitution recall:** 88.2979%.
- **Legitimate bank/OTP/refund/KYC keyword examples:** 3 checked; 0 false positives.
- **Clean URL recall:** 93.4071%.
- **Obfuscated Unicode URL recall:** 93.1946%.
- **Synthetic India-style data:** 0 rows; validation pending.
- **Threshold behavior:** Saved validation-selected thresholds were reused; no test/adversarial labels were used for threshold tuning.

## Submission readiness pass

- **Date:** 2026-12-25
- **Updated:** Duplicate removal before SMS splitting, fresh SMS model/report, held-out PR curve, and adversarial Unicode/character-ngram comparison.
- **Git:** Local `main` repository initialized; no commit or remote created.
- **Git ignore audit:** Raw/processed datasets excluded; deployable model artifacts, metric reports, and empty synthetic authoring template are not ignored.
- **Validation:** 33 backend tests, 3 frontend tests, frontend production build passed.
- **Public deployment:** Not done; GitHub/Render/Vercel accounts and user authorization are required.

## Phase 8 - Deployment and final documentation

- **Date:** 2026-12-25
- **Added:** Render configuration, Vercel configuration, Procfile, README, model card, AI-use disclosure and deployment guide.
- **CI:** GitHub Actions workflow created for backend tests, frontend tests and frontend build.
- **Live deployment:** Not claimed; no public URL was observed.
