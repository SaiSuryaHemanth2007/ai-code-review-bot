# API and provider setup

Start locally with `uvicorn backend.main:app --host 127.0.0.1 --port 8000`.
Swagger: http://127.0.0.1:8000/docs

| Method | Path | Purpose |
|---|---|---|
| GET | /api/v1/health | Service status |
| GET | /api/v1/metrics | Review metrics |
| GET | /api/v1/github/repository | Configured repository |
| GET | /api/v1/github/pulls | Open pull requests |
| GET | /api/v1/github/pulls/{number}/files | Changed files |
| POST | /api/v1/github/pulls/{number}/review | Review and potentially post comments |
| POST | /api/v1/review | Review source code |
| POST | /api/v1/webhooks/github | Signed PR event |

For live reviews configure GROQ_API_KEY and/or GEMINI_API_KEY and corresponding model names in .env. With no keys, only offline evaluation and local diagnostics are appropriate. GitHub credentials are needed only for live GitHub operations. Never provide real tokens in examples. Do not expose these API endpoints without an authenticated gateway and rate limits.

Adapters implement backend/services/providers/base_provider.py. The router attempts providers in order; do not add a provider without tests for invalid JSON, network failures and fallback.
