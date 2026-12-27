# Deployment Guide

## Local setup
1. Install a supported Python version (3.12+ recommended).
2. Create and activate a virtual environment.
3. Install dependencies from `requirements.txt`.
4. Copy `.env.example` to `.env` and configure local values (`DJANGO_DEBUG=True` and a local `DJANGO_SECRET_KEY`).
5. Run `python manage.py migrate`.
6. Create an admin user if needed with `python manage.py createsuperuser`.
7. Run `python manage.py runserver`.

## Environment variables
- `DJANGO_SECRET_KEY` (required when `DJANGO_DEBUG=False`)
- `DJANGO_DEBUG` (`False` in production)
- `DJANGO_ALLOWED_HOSTS` (comma-separated hostnames; on Vercel, `VERCEL_URL`, `VERCEL_BRANCH_URL`, and `VERCEL_PROJECT_PRODUCTION_URL` are added automatically when `VERCEL` is set)
- `DATABASE_URL` (leave empty for local SQLite; set to PostgreSQL URL in production)
- `CSRF_TRUSTED_ORIGINS` (comma-separated `https://` origins; Vercel deployment origins are added automatically when `VERCEL` is set)
- `DJANGO_SECURE_SSL_REDIRECT`, `DJANGO_SESSION_COOKIE_SECURE`, `DJANGO_CSRF_COOKIE_SECURE`, `DJANGO_SECURE_HSTS_SECONDS`

Never commit `.env` or real secrets.

## Vercel Deployment (Step-by-Step)

Vercel builds Django apps using `connectsphere/wsgi.py` (configured in `vercel.json`) and automatically runs `collectstatic` when `STATIC_ROOT` is configured.

> **Important serverless caveats:**
> - **Database:** SQLite cannot persist writes inside Vercel Serverless Functions. You **must** connect a PostgreSQL database (`DATABASE_URL`), such as Neon Postgres from the Vercel Marketplace.
> - **Media uploads:** Vercel's local filesystem is ephemeral and read-only in production. User-uploaded avatars and post images require persistent object storage (e.g., S3-compatible storage or Vercel Blob) before relying on uploads in production. Text posts, auth, profiles, comments, likes, follows, and search work directly with PostgreSQL.

### Step 1 — Push the latest code (including `vercel.json`) to GitHub
```bash
git add .
git commit -m "Add Vercel deployment configuration"
git push origin main
```

### Step 2 — Import the repository into Vercel
1. Open the Vercel Dashboard → **Add New… → Project**.
2. Import your GitHub repository (`manjunathKV929/CodeAlpha_Social_Media_Platform`).
3. Confirm **Framework Preset** is **Django** (detected via `vercel.json` and `connectsphere/wsgi.py`).
4. Do **not** deploy without environment variables — expand **Environment Variables** first (or add them immediately in **Project Settings → Environment Variables**).

### Step 3 — Provision PostgreSQL (Neon via Vercel Marketplace)
Option A (Vercel Dashboard):
1. In your Vercel project → **Storage** tab (or **Integrations → Browse Marketplace**), add **Neon** (Serverless Postgres).
2. Link the database to your ConnectSphere project for **Production** and **Preview**. Vercel automatically injects `DATABASE_URL`.

Option B (Vercel CLI):
```bash
npm i -g vercel
vercel login
vercel link
vercel install neon
```

### Step 4 — Configure Django Environment Variables in Vercel
In **Project Settings → Environment Variables** (Production & Preview), add:
- `DJANGO_SECRET_KEY`: generate a 50+ character random string, e.g.:
  ```bash
  python -c "import secrets; print(secrets.token_urlsafe(50))"
  ```
- `DJANGO_DEBUG`: `False`
- `DJANGO_SECURE_SSL_REDIRECT`: `True`
- `DJANGO_SESSION_COOKIE_SECURE`: `True`
- `DJANGO_CSRF_COOKIE_SECURE`: `True`
- `DJANGO_SECURE_HSTS_SECONDS`: `31536000`
- `DJANGO_ALLOWED_HOSTS` / `CSRF_TRUSTED_ORIGINS`: optional if using default `*.vercel.app` URLs; add custom domains here (e.g. `app.yourdomain.com` and `https://app.yourdomain.com`).

### Step 5 — Run Database Migrations Against Production PostgreSQL
Run migrations once from your local machine against the remote `DATABASE_URL` (using Neon's direct connection string if needed):
```powershell
# Pull Vercel env vars locally into .env.local (never commit .env.local)
vercel env pull .env.local

# Or set DATABASE_URL temporarily in your shell and run migrate:
$env:DATABASE_URL="postgresql://..."
.\.venv\Scripts\python.exe manage.py migrate
```
Optionally create an admin user:
```powershell
.\.venv\Scripts\python.exe manage.py createsuperuser
```

### Step 6 — Deploy and Verify
1. Trigger a production deploy from the Vercel Dashboard (**Redeploy**) or via CLI:
   ```bash
   vercel --prod
   ```
2. Verify the deployment:
   - `GET https://<your-app>.vercel.app/health/` returns `200 {"status": "ok"}` (verifies PostgreSQL connectivity).
   - `GET https://<your-app>.vercel.app/register/` loads with CSS/JS served from `/static/`.
   - Register a user, create a text post, comment, like, and follow.
   - Check runtime logs via Vercel Dashboard → **Logs** or `vercel logs <deployment-url>`.

## General Production Checklist
- `DEBUG=False`, strong unique `DJANGO_SECRET_KEY`, correct `ALLOWED_HOSTS`.
- PostgreSQL database with automated backups.
- HTTPS enabled with secure session and CSRF cookies.
- Static files collected (`collectstatic`) and persistent media storage configured.
- Run `python manage.py check --deploy` and the automated test suite (`python manage.py test -v 2`) before release.
