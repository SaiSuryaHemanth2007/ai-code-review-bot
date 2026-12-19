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

All review, GitHub, history, dashboard and metrics routes require an operator-configured `REVIEW_API_TOKEN` (send it in the Authorization Bearer header or use the Swagger Authorize button). Missing or invalid credentials return 401; missing server token configuration returns 503. This is single-maintainer authentication, not multi-user authorization. Root and health remain public diagnostics; signed webhook requests use their separate HMAC secret and never bypass signature checks in debug mode. Use TLS and a rate-limited gateway for remote access.

For live reviews configure GROQ_API_KEY and/or GEMINI_API_KEY and corresponding model names in .env. With no keys, only offline evaluation and local diagnostics are appropriate. GitHub credentials are needed only for live GitHub operations. Never provide real tokens in examples. Do not expose these API endpoints without an authenticated gateway and rate limits.

Adapters implement backend/services/providers/base_provider.py. The router attempts providers in order; do not add a provider without tests for invalid JSON, network failures and fallback.


### Incomplete reviews

Direct source reviews return HTTP 503 with a failure message when no provider can review the source. PR review responses include `success`, `verdict` and `statistics.files_attempted`. Only successfully reviewed files count toward `files_reviewed`. Eligible files without a patch count toward `files_unavailable` and make the review incomplete. Unsupported or intentionally ignored files count toward `files_skipped`. Inline comments are only posted on confirmed changed lines of the reviewed file. A failed, partial or no-eligible-files review has `success: false` and `quality: null`; the posted report explicitly warns about incomplete coverage. Background jobs are marked failed rather than completed in this case. Incomplete results are not saved to scored history. Health endpoint success only confirms the process is running, not provider readiness.
