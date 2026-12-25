# Phase 5 REST API and Triage Results

## Implemented

- Flask application factory.
- Environment-based CORS origins.
- Lazy Joblib loading for SMS and URL artifacts.
- `GET /api/health`.
- `POST /api/analyze/sms`.
- `POST /api/analyze/whatsapp`.
- `POST /api/analyze/url`.
- `GET /api/metrics`.
- `GET /api/model-card`.
- Transparent rule-based scam categorization.
- SMS model feature contributions.
- URL lexical indicators and global Random-Forest importance disclosure.
- Borderline uncertainty warnings.
- Context-specific safe recommendations.
- Conservative SMS/text plus URL combined risk selection using the maximum probability.

## Risk disclosure

The combined SMS risk is not presented as calibrated fraud probability. It is a conservative triage rule that uses the largest uncalibrated or calibrated model probability among text and URL components.

## Live probes

The Flask development server was started and returned successful responses for:

- `/api/health`
- `/api/analyze/sms`
- `/api/analyze/url`

The server used only pre-click URL parsing and made no network request for submitted URLs.

## Test results

The backend suite executed 23 tests and passed.

Test coverage includes:
- Empty and oversized input handling.
- SMS response schema.
- Malformed URLs.
- SMS and URL model fitting/loading.
- Legitimate OTP and bank/refund messages.
- WhatsApp SMS-model disclosure.
- Metrics availability.
- Scam categorization.
