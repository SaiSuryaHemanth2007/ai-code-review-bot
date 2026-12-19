# Security policy

## Reporting

Use GitHub private vulnerability reporting under Security if enabled; otherwise contact the maintainer privately through their GitHub profile. Do not open a public issue with an exploit, credentials, or private source. Include the affected commit, reproduction, potential impact and proposed mitigation. No response-time SLA is promised.

## Safe operation

- Run the app on localhost by default. For remote deployment enforce HTTPS, authenticated access to API endpoints, rate limits and isolation at a trusted reverse proxy. The signed webhook is the only intended public ingress; do not expose the generic review/history API.
- Configure a random separate REVIEW_API_TOKEN for protected API routes; they fail closed without it. Treat it as a single-maintainer credential and rotate if exposed. Webhooks always verify the HMAC, including in debug mode. Set DEBUG=false, configure a unique GITHUB_WEBHOOK_SECRET and restrict GitHub credentials to the single intended repo; minimal permissions: metadata and contents read, pull requests read/write where inline comments are enabled. Avoid broad personal tokens.
- AI providers receive selected code/diffs; only use authorized source and understand provider retention policies. Model output is untrusted and advisory. Never execute suggested code automatically.
- Prompt instructions are defense in depth, not a guarantee against prompt injection. Review generated comments before acting.
- Keep local SQLite files private, including journals and backups. Historical cache/history database snapshots remain in Git history; do not assume deleting a file from main removes past exposure. Review source-derived findings privately and rotate credentials if exposure is discovered. History rewriting requires a coordinated maintainer decision.

## Cache and deployment recovery

- Only successful reviews are cached. Failed or malformed entries are ignored so recovered providers can retry the same patch.
- Cache keys include the review policy version, configured repository and model names. Bump `REVIEW_POLICY_VERSION` in `backend/utils/review_cache.py` whenever prompts, review rules or validation change. Earlier policy entries are not reused. Old entries may remain on disk; the cache can be cleared independently of history.
- The persistent volume contains private history and cache data. Never reuse it across repositories or audiences without authorization; changing repository settings is not strong history isolation. Do not delete authorized history when clearing only the cache.
- A process health check does not prove live review readiness. Confirm provider availability through an authorized real review before enabling webhook intake.

## Supported versions

The latest released version is the intended support target; development builds are experimental.
