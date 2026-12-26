# API Specification

Use `/api/` as the JSON API prefix with Django REST Framework (`SessionAuthentication`). All protected endpoints require an authenticated session (`401 Unauthorized` when unauthenticated), and all unsafe methods (`POST`, `PATCH`, `DELETE`) require a valid CSRF token (`403 Forbidden` when missing/invalid).

## Authentication
| Method | Endpoint | Auth | Purpose |
|---|---|---|---|
| GET | `/api/auth/csrf/` | AllowAny | Issue/read CSRF token cookie |
| POST | `/api/auth/register/` | AllowAny (throttled `10/min`) | Create account + `Profile` and start session (`201`) |
| POST | `/api/auth/login/` | AllowAny (throttled `10/min`) | Start session (`200`), or `400` on invalid credentials |
| POST | `/api/auth/logout/` | Authenticated | End session (`200`) |
| GET | `/api/auth/me/` | Authenticated | Current user's private summary including `email` (`200`) |

## Profiles and users
All public user endpoints exclude `email` and password data.
| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/users/?q=` | Paginated active user search by username |
| GET | `/api/users/{id}/` | Public profile with server-derived counts (`posts_count`, `followers_count`, `following_count`, `is_following`) |
| PATCH | `/api/profile/` | Update own profile (supports JSON or multipart form data for `avatar` and `remove_avatar`) |
| GET | `/api/users/{id}/followers/` | Paginated list of followers |
| GET | `/api/users/{id}/following/` | Paginated list of followed users |

## Posts and comments
| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/posts/` | Paginated personalized home feed (own + followed users' posts, newest first), or `?author={id}` for a user's posts |
| POST | `/api/posts/` | Create post with required text (`<= 2000` chars) and optional validated image (`201`) |
| GET | `/api/posts/{id}/` | Post details (`200` or `404`) |
| PATCH | `/api/posts/{id}/` | Edit own post (`200` or `403` for non-author) |
| DELETE | `/api/posts/{id}/` | Delete own post (`204` or `403` for non-author) |
| GET | `/api/posts/{id}/comments/` | Paginated comments for post in chronological order (`200` or `404`) |
| POST | `/api/posts/{id}/comments/` | Add comment (`<= 1000` chars) (`201` or `404`) |
| DELETE | `/api/comments/{id}/` | Delete own comment (`204` or `403` for non-author) |

## Likes and follows (REST-style idempotent create/delete)
| Method | Endpoint | Behavior |
|---|---|---|
| POST | `/api/posts/{id}/like/` | Create like (`201` if created, `200` if already liked); returns `{"liked": true, "likes_count": <int>}` |
| DELETE | `/api/posts/{id}/like/` | Remove current user's like (`200`); returns `{"liked": false, "likes_count": <int>}` |
| POST | `/api/users/{id}/follow/` | Follow user (`201` if created, `200` if already following, `400` on self-follow); returns `{"following": true, "followers_count": <int>, "following_count": <int>}` |
| DELETE | `/api/users/{id}/follow/` | Unfollow user (`200`); returns `{"following": false, "followers_count": <int>, "following_count": <int>}` |

## System
| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/health/` | Database connectivity readiness probe (`200 {"status": "ok"}`) |

## Response conventions
- Consistent JSON error shape: `{"detail": "Human-readable message"}` (plus `"errors": {...}` for field-level validation failures).
- Status codes: `201 Created`, `200 OK`, `204 No Content`, `400 Bad Request`, `401 Unauthorized`, `403 Forbidden`, `404 Not Found`, `429 Too Many Requests`.
- Paginated responses follow DRF `PageNumberPagination` (`{"count": ..., "next": ..., "previous": ..., "results": [...]}`), default `page_size=10`, max `50`.
- Never expose password hashes, email addresses in public profile responses, secret fields, or internal stack traces.
