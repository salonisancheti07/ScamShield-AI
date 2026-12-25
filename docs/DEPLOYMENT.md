# Deployment Guide

## Backend on Render

1. Push the repository to GitHub.
2. Create a new Render Web Service.
3. Set the root repository to the ScamShield repository.
4. Confirm the service compute plan is `Free`; `render.yaml` pins it to Render's free web-service plan.
5. Use `pip install -r backend/requirements.txt`.
6. Use `gunicorn --bind 0.0.0.0:$PORT backend.app:app`.
7. Set `CORS_ALLOWED_ORIGINS` to the exact Vercel frontend origin.
8. Set `FLASK_ENV=production`.
9. Ensure `backend/models/sms.joblib` and `backend/models/url.joblib` are included in the repository or otherwise provided reproducibly.

Render free-tier instances can sleep when idle. The first request may take longer than the subsequent request.

## Frontend on Vercel

1. Import the GitHub repository in Vercel.
2. Set the root directory to `frontend`.
3. Set `VITE_API_BASE_URL` to the Render backend origin.
4. Build command: `npm run build`.
5. Output directory: `dist`.
6. `vercel.json` preserves client-side routes.

The frontend loads without authentication.

## Local setup

```powershell
cd "C:\Users\salon\OneDrive\Desktop\ScamShield AI"
py -3.12 -m venv .venv
.venv\Scripts\activate
python -m pip install -r backend\requirements.txt
cd frontend
npm ci
npm run dev
```

In another terminal:

```powershell
cd "C:\Users\salon\OneDrive\Desktop\ScamShield AI"
.venv\Scripts\python.exe backend\app.py
```
