# Security Model and Review Checklist

## Threats and controls
| Threat | Required control |
|---|---|
| SQL injection | Django ORM; parameterized queries for any raw SQL |
| XSS | Template auto-escaping; avoid `safe` and unsafe `innerHTML` |
| CSRF | Django CSRF middleware and valid tokens |
| Broken access control | Server-side authentication and object ownership checks |
| Credential exposure | Environment variables; never commit `.env` |
| Weak passwords | Django password validators and hashing |
| Malicious uploads | File size/type/content validation; safe storage |
| Brute force | Sensible login throttling/rate limiting |
| Data leakage | Explicit serializers and minimal public fields |
| Session theft | HTTPS and secure cookie settings |
| Dependency risk | Pin dependencies and review updates |

## Secure development rules
- Never trust user IDs, ownership flags, counts or permissions sent by the client.
- Validate all input on the server.
- Use Django ORM; avoid string-built SQL.
- Keep `SECRET_KEY`, database credentials and email credentials outside source control.
- Use a separate production configuration.
- Set `DEBUG=False` in production.
- Configure `ALLOWED_HOSTS`.
- Configure HTTPS, secure cookies and trusted origins.
- Limit upload sizes at application and hosting layers.
- Do not return stack traces to users.
- Log security-relevant events without logging passwords, tokens or sensitive payloads.

## Upload policy
Allow only necessary image formats. Verify decoded image content and impose file-size and dimension limits. Store uploads under generated names. Do not serve user uploads as executable content.

## Privacy
Expose only required public profile fields. Do not expose email or internal account fields through public endpoints.

## Verification
Run Django's deployment checks, automated tests, dependency checks and manual authorization tests. Document findings and unresolved risks. Never describe the application as unhackable or perfectly secure.
