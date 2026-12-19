# Security policy

## Reporting

Use GitHub private vulnerability reporting under Security if enabled; otherwise contact the maintainer privately through their GitHub profile. Do not open a public issue with an exploit, credentials, or private source. Include the affected commit, reproduction, potential impact and proposed mitigation. No response-time SLA is promised.

## Safe operation

- Run the app on localhost by default. For remote deployment enforce HTTPS, authenticated access to API endpoints, rate limits and isolation at a trusted reverse proxy. The signed webhook is the only intended public ingress; do not expose the generic review/history API.
- Set DEBUG=false, configure a unique GITHUB_WEBHOOK_SECRET and restrict GitHub credentials to the single intended repo; minimal permissions: metadata and contents read, pull requests read/write where inline comments are enabled. Avoid broad personal tokens.
- AI providers receive selected code/diffs; only use authorized source and understand provider retention policies. Model output is untrusted and advisory. Never execute suggested code automatically.
- Prompt instructions are defense in depth, not a guarantee against prompt injection. Review generated comments before acting.
- Keep local SQLite files private. A historical tracked database exists in Git history; maintainers must inspect it privately and rotate credentials if exposure is discovered, without rewriting history casually.

## Supported versions

The latest released version is the intended support target; development builds are experimental.
