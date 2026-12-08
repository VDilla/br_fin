# API contract

All application routes are under /api/v1. Register, login, health and status are public. Other assignment and profile routes require an Authorization: Bearer token.

Implemented routes:
- POST /auth/register, POST /auth/login, POST /auth/logout, GET /auth/me, PUT /auth/settings
- GET/POST /assignments, GET/PATCH/DELETE /assignments/{id}
- POST /assignments/{id}/documents, POST /assignments/{id}/documents/text
- POST /assignments/{id}/brief/analyze, POST /assignments/{id}/rubric/analyze
- PUT/DELETE /assignments/{id}/plan, POST /assignments/{id}/ask
- POST /assignments/{id}/review/text

Ownership checks are applied before assignment reads or updates. A foreign assignment ID returns 404.
