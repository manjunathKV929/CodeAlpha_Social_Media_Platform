# MASTER AI DEVELOPMENT PROMPT — CONNECTSPHERE

Act as a senior full-stack engineer, Django architect, frontend developer, database designer and application security reviewer.

Build **ConnectSphere**, a complete mini social media web application, using:
- Frontend: HTML5, CSS3 and vanilla JavaScript.
- Backend: Python and Django.
- Database: SQLite for local development, with a production-compatible PostgreSQL configuration.
- Django REST Framework may be used for a consistent JSON API if appropriate. Choose one API approach and use it consistently.

## 1. Mandatory documentation-first workflow
Before changing code, read every file in `docs/` and the root `README.md`. Treat the documentation as the source of truth. Inspect the existing repository, identify its current structure and preserve working code. If documentation conflicts or an essential requirement is unclear, report the issue and make the smallest reasonable documented decision; do not silently invent scope.

## 2. Required functionality
Implement and test:
1. Registration, login and logout using Django authentication and secure password hashing.
2. User profiles with username, display name, avatar, bio, optional website and location.
3. Create, view, edit and delete posts; users may edit/delete only their own posts.
4. Optional image attachment to posts with server-side upload validation.
5. Comments on posts; users may delete only their own comments.
6. Like/unlike posts with duplicate likes prevented at database level.
7. Follow/unfollow users; prevent duplicate relationships and self-following at database level.
8. Followers and following lists.
9. A paginated home feed containing the current user's posts and posts from accounts they follow.
10. Search users by username.
11. Responsive, accessible desktop and mobile UI.
12. Useful loading, empty, success and error states.

## 3. Data model
Use Django's built-in User model unless the requirements genuinely require a custom user model. Implement Profile, Post, Comment, Like and Follow with correct foreign keys, deletion behavior, timestamps, indexes and uniqueness/check constraints. Ensure one profile per user. Derive counts from persisted data; never trust counts sent by the browser.

## 4. Frontend requirements
Use semantic HTML, modular CSS and vanilla JavaScript. Build registration, login, feed, profile, edit profile, post creation/editing, comments, followers/following and search experiences. Use Fetch for API integration if using JSON endpoints. Handle non-2xx responses and network errors. Include CSRF tokens for unsafe session-authenticated requests. Render untrusted user content safely; do not insert it using unsafe `innerHTML`. Do not store passwords or session identifiers in localStorage.

Design direction: clean, professional, minimal and user-friendly. Use consistent typography, spacing and restrained colors. Avoid excessive gradients, glassmorphism, neon effects and unnecessary animations. Ensure keyboard focus, labels, alt text and responsive layouts.

## 5. Backend and security requirements
- Validate all input on the server.
- Require authentication for protected actions.
- Enforce object-level ownership checks on every update/delete.
- Use Django ORM; avoid string-built SQL.
- Use database constraints for unique likes and follows and a check against self-following.
- Use transactions where operations must be atomic.
- Protect state-changing requests with CSRF.
- Configure secure production cookies, HTTPS, `DEBUG=False`, `ALLOWED_HOSTS` and environment-based secrets.
- Validate uploaded image content, decoding, type, size and dimensions; generate safe storage names.
- Apply reasonable rate limiting to sensitive endpoints.
- Do not expose email or private account fields in public profile responses.
- Never claim the application is unhackable.

## 6. Development sequence
Phase 1: inspect repository and documentation; report plan.
Phase 2: configure Django project, settings, static files and environment.
Phase 3: implement models, constraints and migrations.
Phase 4: implement authentication.
Phase 5: implement profiles.
Phase 6: implement posts and safe image uploads.
Phase 7: implement comments.
Phase 8: implement likes and follows.
Phase 9: implement personalized feed and user search.
Phase 10: integrate and polish frontend.
Phase 11: run automated and manual tests; fix defects.
Phase 12: perform security review and deployment checks.
Phase 13: update README and documentation.

Complete each phase in small, reviewable increments. Do not mark a phase complete until its tests or verification have actually been performed.

## 7. Testing
Add automated tests for registration, login/logout, profile creation/editing, post CRUD, upload validation, comments, likes, duplicate prevention, follow/unfollow, self-follow prevention, feed filtering, pagination, CSRF behavior and object-level permissions. Test anonymous access and attempts to modify another user's data. Run the suite and report exact commands and actual results. Never fabricate test results.

## 8. Code quality and constraints
- Follow Django conventions and keep modules reusable.
- Avoid duplicate business logic and unnecessary dependencies.
- Do not use fake hardcoded data as a substitute for database integration.
- Do not leave visible buttons or links non-functional.
- Do not make unrelated changes.
- Do not delete existing working features.
- Keep `.env` and secrets out of Git.
- Add migrations and update documentation when schema or behavior changes.
- If a feature cannot be completed, state why and mark it incomplete.

## 9. Final deliverables
Provide:
- Complete source code with organized frontend and backend.
- Database models and migrations.
- Functional core social features.
- API documentation.
- Automated tests and their actual results.
- Security review with findings and remaining risks.
- `.env.example` without real secrets.
- Setup and deployment instructions.
- A concise feature completion table.

Final objective: deliver a genuinely functional, maintainable, secure-by-design mini social media application that follows all supplied documentation. Do not claim production readiness without completing deployment, security and operational checks.
