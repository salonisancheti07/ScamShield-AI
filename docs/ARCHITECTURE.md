# ScamShield AI — Phase 1 Architecture

## Runtime flow

1. React sends text or a URL to a Flask REST endpoint.
2. Flask validates the payload and the maximum length.
3. SMS or WhatsApp text is normalized and analyzed by a pre-trained SMS pipeline.
4. URL text is parsed without network access and converted into lexical features.
5. Scam category and phrase indicators are produced by a separate transparent rule module.
6. The API returns a risk score, level, category, explanations, uncertainty warning, and recommendations.
7. The frontend renders all data; URL values remain non-clickable text.

## Repository layout

- `frontend/`: Vite React application.
- `backend/app.py`: Flask application factory and startup model loading.
- `backend/routes/`: API route definitions.
- `backend/services/`: request validation and response composition.
- `backend/ml/`: preprocessing, models, explanations, and categorization.
- `backend/tests/`: backend behavior tests.
- `scripts/`: reproducible data, training, evaluation, adversarial, and audit scripts.
- `backend/data/`: raw, processed, and synthetic data (ignored).
- `backend/models/`: serialized model artifacts (ignored; only small deployment artifacts will be committed later if size permits).
- `backend/reports/` and `backend/figures/`: generated evaluation outputs (ignored until verified).
- `docs/`: model card, source inventory, setup notes, and experiment documentation.

## Selected design principles

- Training vectorizers and model thresholds are fitted only on training/validation data.
- Synthetic India-style messages are never used for training or threshold tuning.
- URL analysis is lexical and pre-click only; no submitted URL is fetched or visited.
- A separate heuristic category is not presented as a trained classifier.
- Evaluation metrics are generated from scripts, not hardcoded in the frontend.
- No private message content is stored or logged.
