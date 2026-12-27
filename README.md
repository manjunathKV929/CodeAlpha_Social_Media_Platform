# ConnectSphere

ConnectSphere is a full-stack mini social media web application built with HTML5, CSS3, vanilla JavaScript, Python, Django, and Django REST Framework. It uses SQLite for local development and supports PostgreSQL via `DATABASE_URL` in production.

## Implemented Features

| Feature | Status | Notes |
|---|---|---|
| Registration, login, logout | Implemented & verified | Django `create_user`, password validators, session rotation, CSRF protection |
| User profiles & editing | Implemented & verified | One-to-one `Profile` (`display_name`, `bio`, `avatar`, `website`, `location`), public profile omits `email` |
| Posts CRUD & image uploads | Implemented & verified | Text required (`<= 2000` chars), optional image (`<= 5 MB`), Pillow decode/dimension/EXIF sanitization, UUID filenames |
| Comments | Implemented & verified | Chronological pagination, blank/length (`<= 1000`) validation, author-only deletion |
| Likes & unlike | Implemented & verified | DB `UniqueConstraint(user, post)`, atomic `POST`/`DELETE`, server-derived counts |
| Follow & unfollow | Implemented & verified | DB `UniqueConstraint(follower, following)` + `CheckConstraint` preventing self-follow |
| Followers & following lists | Implemented & verified | Paginated public user summaries with follow toggle |
| Personalized home feed | Implemented & verified | DB-filtered (`author == user` or followed accounts), newest first, paginated |
| User search | Implemented & verified | Case-insensitive paginated username search (`GET /api/users/?q=`) |
| Responsive accessible UI | Implemented & verified | Semantic HTML5, modular CSS, vanilla JS `fetch` with safe DOM APIs (no unsafe `innerHTML`) |

## Project Structure

- `connectsphere/` — Django project settings, URL routing, ASGI/WSGI entry points.
- `core/` — Template views, `/health/` readiness check, custom DRF session auth & exception handler, pagination, object permissions, Pillow upload validator.
- `accounts/` — `Profile` model, registration service, auth/profile/search/relationship APIs.
- `social/` — `Post`, `Comment`, `Like`, `Follow` models, feed/post/comment/like/follow APIs.
- `templates/` — Semantic HTML5 Django templates.
- `static/` — Modular CSS (`tokens.css`, `base.css`, `components.css`), vanilla JS (`api.js`, `ui.js`, `auth.js`, `post-card.js`, `feed.js`, `profile.js`, `post-detail.js`, `search.js`), and local default avatar SVG.
- `ConnectSphere_Documentation/` — Product, architecture, schema, API, security, UI/UX, test plan, and deployment docs.

## Local Setup

1. Create and activate a virtual environment:
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\activate
   ```
   (On macOS/Linux: `source .venv/bin/activate`)
2. Install pinned dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Create `.env` from `.env.example`:
   ```bash
   cp .env.example .env
   ```
   Set a strong `DJANGO_SECRET_KEY` and `DJANGO_DEBUG=True` for local development. Never commit `.env`.
4. Apply database migrations:
   ```bash
   python manage.py migrate
   ```
5. Optionally create a superuser for `/admin/`:
   ```bash
   python manage.py createsuperuser
   ```
6. Start the development server:
   ```bash
   python manage.py runserver
   ```
   Visit `http://127.0.0.1:8000/register/` or `http://127.0.0.1:8000/login/`.

## API Summary

All API endpoints are served under `/api/` using Django REST Framework with `SessionAuthentication` (enforcing CSRF on unsafe methods and returning `401` for unauthenticated requests and `403` for forbidden actions). See [API_SPEC.md](file:///c:/Users/User/OneDrive/Desktop/codealpha_02/ConnectSphere_Documentation/docs/API_SPEC.md) for the full contract.

- Auth: `GET /api/auth/csrf/`, `POST /api/auth/register/`, `POST /api/auth/login/`, `POST /api/auth/logout/`, `GET /api/auth/me/`
- Profiles & Users: `GET /api/users/?q=`, `GET /api/users/{id}/`, `PATCH /api/profile/`, `GET /api/users/{id}/followers/`, `GET /api/users/{id}/following/`
- Posts & Comments: `GET /api/posts/` (feed, or `?author={id}`), `POST /api/posts/`, `GET /api/posts/{id}/`, `PATCH /api/posts/{id}/`, `DELETE /api/posts/{id}/`, `GET /api/posts/{id}/comments/`, `POST /api/posts/{id}/comments/`, `DELETE /api/comments/{id}/`
- Likes & Follows: `POST /api/posts/{id}/like/`, `DELETE /api/posts/{id}/like/`, `POST /api/users/{id}/follow/`, `DELETE /api/users/{id}/follow/`
- Health: `GET /health/`

## Verification & Automated Tests

Run the full test suite:
```bash
python manage.py test -v 2
```
Latest observed run: **26 tests in 81.297s — `OK`** (covering registration, login/logout, CSRF enforcement, anonymous 401 checks, profile privacy & ownership, safe image decoding & sanitization, post CRUD & permissions, comment lifecycle, like & follow DB constraints, self-follow prevention, personalized feed filtering & pagination, login throttling, and Vercel host/CSRF configuration).

## Production & Deployment Checklist

- Set `DJANGO_DEBUG=False` and a unique `DJANGO_SECRET_KEY` (50+ random chars).
- Set `DJANGO_ALLOWED_HOSTS` and `CSRF_TRUSTED_ORIGINS` to your production domain(s).
- Configure `DATABASE_URL` to point to PostgreSQL (`postgresql://user:password@host:5432/dbname`).
- Terminate HTTPS at your reverse proxy and keep `DJANGO_SECURE_SSL_REDIRECT=True`, `DJANGO_SESSION_COOKIE_SECURE=True`, `DJANGO_CSRF_COOKIE_SECURE=True`, and `DJANGO_SECURE_HSTS_SECONDS=31536000`.
- Run `python manage.py collectstatic --noinput` (served via WhiteNoise) and `python manage.py migrate`.
- Configure persistent, access-controlled object/volume storage for `MEDIA_ROOT` before deploying to production.
- Verify with `python manage.py check --deploy` (passes with 0 issues when production env vars are set).

## Deploying to Vercel

This repository includes [vercel.json](vercel.json) (`"framework": "django"`, `connectsphere/wsgi.py` entrypoint) and `.vercelignore`, plus automatic `VERCEL_*` hostname/CSRF support in `connectsphere/settings.py`.

See [DEPLOYMENT.md](ConnectSphere_Documentation/docs/DEPLOYMENT.md#vercel-deployment-step-by-step) for the complete step-by-step Vercel + Neon Postgres deployment guide.
