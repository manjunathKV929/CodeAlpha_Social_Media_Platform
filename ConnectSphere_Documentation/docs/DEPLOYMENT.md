# Deployment Guide

## Local setup
1. Install a supported Python version.
2. Create and activate a virtual environment.
3. Install dependencies from `requirements.txt`.
4. Copy `.env.example` to `.env` and configure local values.
5. Run `python manage.py migrate`.
6. Create an admin user if needed with `python manage.py createsuperuser`.
7. Run `python manage.py runserver`.

## Environment variables
Document at least:
- `DJANGO_SECRET_KEY`
- `DJANGO_DEBUG`
- `DJANGO_ALLOWED_HOSTS`
- `DATABASE_URL` or documented database settings
- `CSRF_TRUSTED_ORIGINS` where required

Never commit actual secrets.

## Production checklist
- `DEBUG=False`.
- Strong unique secret key.
- Correct `ALLOWED_HOSTS`.
- PostgreSQL or another supported production database.
- HTTPS enabled.
- Secure session and CSRF cookies.
- Static files collected with `collectstatic`.
- Persistent media storage configured.
- Database backups configured.
- Logging and error monitoring configured.
- Dependencies reviewed and pinned.
- Run `python manage.py check --deploy`.

## Media
Local media storage is for development only unless the hosting platform explicitly provides persistent storage. Configure production media storage and access controls.

## Release verification
Run migrations, automated tests, deployment checks and smoke tests before announcing a release.
