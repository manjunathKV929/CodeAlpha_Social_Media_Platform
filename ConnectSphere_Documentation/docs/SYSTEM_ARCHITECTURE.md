# System Architecture

## 1. Architecture
Use a conventional browser → Django application → relational database architecture.

- Frontend: semantic HTML templates/pages, CSS and vanilla JavaScript.
- Backend: Django views or Django REST Framework endpoints.
- Authentication: Django session authentication.
- Database: SQLite for local development; PostgreSQL for production.
- Media: local `MEDIA_ROOT` during development; production object storage or an explicitly configured persistent media service.

## 2. Suggested Django apps
- `accounts`: registration, login/logout, profile.
- `social`: posts, comments, likes, follows and feed.
- `core`: shared landing page, health check and shared utilities if needed.

Avoid splitting into too many apps for this project.

## 3. Request lifecycle
1. Browser sends an HTTP request.
2. Django middleware processes session, security and CSRF.
3. URL resolver routes to a view.
4. View validates input and checks authentication/ownership.
5. Model/ORM performs database operations.
6. View returns HTML or JSON with an appropriate status code.
7. Frontend renders the response and handles loading/error states.

## 4. Authentication flow
- Registration validates input and creates a Django user with `create_user`.
- Login uses Django authentication.
- Session cookie is HttpOnly and Secure in production.
- State-changing requests include CSRF token.
- Logout invalidates the session.

## 5. Core data relationships
- User 1—1 Profile.
- User 1—many Posts.
- Post 1—many Comments.
- User many—many Posts through Like.
- User many—many Users through Follow, with explicit follower/following direction.

## 6. Frontend structure
Keep frontend code modular:
- `static/css/` for styles.
- `static/js/api.js` for shared fetch/CSRF helpers.
- `static/js/feed.js`, `profile.js`, `post-form.js` for page behavior.
- Templates in app-specific `templates/` folders.

If using Django templates, do not duplicate backend-rendered data into unsafe inline JavaScript. Serialize data safely or use JSON endpoints.

## 7. API approach
Use Django REST Framework if the project benefits from a consistent JSON API. Otherwise, Django JSON views are acceptable for a small project. Pick one approach and document it; do not mix patterns arbitrarily.

## 8. Deployment topology
- Reverse proxy/hosting platform terminates HTTPS.
- Django application runs with a production WSGI/ASGI server.
- PostgreSQL stores relational data.
- Static assets are collected with `collectstatic`.
- Media storage is persistent and access-controlled.
- Secrets are supplied through environment variables.

## 9. Architecture decisions
- Prefer server-side authorization and validation.
- Use database constraints for uniqueness and relationship integrity.
- Use pagination for feeds, comments and user search.
- Use transactions for operations that must be atomic.
- Do not rely on client-side counts or ownership flags.
