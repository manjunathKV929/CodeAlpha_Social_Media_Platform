# ConnectSphere

A mini social media web application built with HTML5, CSS3, vanilla JavaScript, Django, and Django REST Framework.

## Features
- Registration, login, and logout with Django session authentication and CSRF protection.
- User profiles (`Profile`) with display name, bio, avatar upload, website, location, and derived counts.
- Text and image posts (create, view, edit, delete by author only) with Pillow-based upload validation.
- Comments (create, paginated list, delete by comment author only).
- Likes and unlike with DB `UniqueConstraint(user, post)`.
- Follow and unfollow with DB `UniqueConstraint(follower, following)` and `CheckConstraint` preventing self-follow.
- Personalized newest-first paginated home feed and paginated username search.
- Responsive, accessible interface with loading, empty, success, and error states.

## Technology
- Frontend: HTML5, CSS3, vanilla JavaScript (ES modules + `fetch`).
- Backend: Python 3.13, Django 6.1.4, Django REST Framework 3.18.3, Pillow 13.0.0, WhiteNoise 6.12.0.
- Database: SQLite for development; PostgreSQL-compatible via `DATABASE_URL` (`dj-database-url` + `psycopg[binary]`).

## Getting started
Run from the workspace root:

```bash
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
# macOS/Linux:
# source .venv/bin/activate

pip install -r requirements.txt
copy .env.example .env
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Never commit `.env` or real secrets.

## Documentation
See the `docs/` directory for product requirements, architecture, schema, API, security, design, testing, and deployment guidance.

## Status
- Core backend models, constraints, migrations, DRF API, templates, modular CSS/JS frontend, and 25 automated tests (`core`, `accounts`, `social`) are implemented and verified (`python manage.py test -v 2`: 25/25 passing). See root [README.md](../README.md) for local setup and deployment instructions.
- Production deployment still requires configuring a production PostgreSQL instance, persistent media storage, HTTPS reverse proxy, and running `collectstatic` and `check --deploy` in the target environment.
