# API documentation

The API Gateway is the frontend's public API at `http://localhost:8000/api/`.
Its Swagger UI documents the Gateway route groups. Each Django service also
publishes its detailed OpenAPI schema and Swagger UI for service-level work.

| Component | Swagger UI | OpenAPI schema | ReDoc |
| --- | --- | --- | --- |
| API Gateway | `http://localhost:8000/api/docs/` | `http://localhost:8000/api/schema/` | `http://localhost:8000/api/redoc/` |
| Auth | `http://localhost:8001/api/docs/` | `http://localhost:8001/api/schema/` | `http://localhost:8001/api/redoc/` |
| Question | `http://localhost:8002/api/docs/` | `http://localhost:8002/api/schema/` | `http://localhost:8002/api/redoc/` |
| Exam | `http://localhost:8003/api/docs/` | `http://localhost:8003/api/schema/` | `http://localhost:8003/api/redoc/` |
| Attempt | `http://localhost:8004/api/docs/` | `http://localhost:8004/api/schema/` | `http://localhost:8004/api/redoc/` |
| Grading | `http://localhost:8005/api/docs/` | `http://localhost:8005/api/schema/` | `http://localhost:8005/api/redoc/` |
| Notification | `http://localhost:8006/api/docs/` | `http://localhost:8006/api/schema/` | `http://localhost:8006/api/redoc/` |
| Reporting | `http://localhost:8007/api/docs/` | `http://localhost:8007/api/schema/` | `http://localhost:8007/api/redoc/` |

The Gateway forwards these prefixes while preserving the remaining path and
query string:

- `/api/auth/`
- `/api/questions/`
- `/api/exams/`
- `/api/attempts/`
- `/api/grading/`
- `/api/notifications/`
- `/api/reports/`

Use a bearer access token for protected routes. Registration, login, and token
refresh are public. The internal exam grading and grading trigger routes are
not exposed through the Gateway.
