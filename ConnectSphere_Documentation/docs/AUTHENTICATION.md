# Authentication and Account Security

## Requirements
- Use Django's built-in authentication system.
- Create users with `create_user`; never assign raw passwords.
- Use Django password validators.
- Normalize email consistently and enforce the project's chosen uniqueness policy.
- Use session authentication for the browser application.
- Protect all state-changing requests with CSRF.
- Require authentication for creating posts, comments, likes, follows and editing profiles.

## Registration
Validate username, email and password. Return field-level validation errors. Do not reveal sensitive account-existence details unnecessarily. Create the associated profile reliably.

## Login and logout
Use Django's authentication functions. Rotate or establish the session appropriately on login. Logout must invalidate the session. Do not implement custom password storage.

## Session settings
In production:
- `SESSION_COOKIE_SECURE = True`
- `CSRF_COOKIE_SECURE = True`
- `SESSION_COOKIE_HTTPONLY = True`
- Configure `SameSite` deliberately.
- Use HTTPS.
- Set a suitable session expiry.
- Keep `DEBUG = False`.

## Password reset
Password reset is optional for the first release. If implemented, use Django's built-in password reset flow and configure email securely. Do not create a home-grown reset-token mechanism.

## Authorization
Authentication proves identity; it does not grant ownership. Every update/delete action must verify the object belongs to the current user.
