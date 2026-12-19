# Architecture

GitHub webhook (HMAC verification) → event service → job manager → background worker → review service → provider router (Groq / Gemini) → structured review → diff mapping and GitHub comments.

The API also supports direct reviews, history, metrics and health. SQLite caches findings and records review history under backend/data. The application targets one configured GitHub repository; it is not a multi-tenant service. Provider adapters implement BaseAIProvider and return success, summary, issues, and an optional error. The router tries the next provider on failure.

The offline evaluation package uses a committed ground truth and saved findings to compute detection precision, recall, F1 and category/severity classification; it does not call any model.

Trust boundaries: incoming PRs and model responses are untrusted, tokens remain server-side, and human review is required. The signed webhook and API ingress need separate access controls in hosted setups. See SECURITY.md.
