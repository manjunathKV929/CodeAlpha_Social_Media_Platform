# Backend Guidelines

## Django conventions
- Use supported Django versions and pin dependencies.
- Organize functionality into `accounts`, `social` and optionally `core`.
- Keep models focused on data and relationships.
- Put reusable business operations in services/helpers where useful.
- Keep views thin and explicit.
- Use forms or serializers for validation.
- Use named URL routes.
- Add migrations to version control.

## API
Choose Django REST Framework or Django JSON views and use it consistently. Return predictable JSON and HTTP status codes. Paginate collection endpoints.

## Permissions
Enforce authentication and object-level permissions on every protected action. Never rely on hidden buttons or frontend checks.

## Database
Use ORM queries, indexes and constraints. Use `transaction.atomic()` for multi-step operations that must succeed or fail together.

## Errors and logging
Return useful safe errors. Log server details privately; never expose tracebacks or secrets to clients.

## Configuration
Read secrets and environment-specific settings from environment variables. Keep development and production settings distinct.
