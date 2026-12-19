# AI Code Review Bot v1.1.0 — prepared release notes

**Status: release candidate; publication requires maintainer approval.**

A security and contributor-readiness update for a public, MIT-licensed AI code review project.

## Highlights
- Secure default API access using a separately configured bearer token; always validate incoming GitHub webhook signatures.
- Explicit incomplete review results rather than false quality scores; validate provider output, prevent reuse of failed results and version the cache by policy.
- Provider-optional startup for local diagnostics; verified Docker Compose startup, offline evaluator and reproducible test suite.
- Dependency upgrades and a strict vulnerability scanner in CI.
- Installable, dependency-free evaluator, deterministic one-to-one matching and independent ground-truth support.
- Updated contributor and security policies and documentation.

## Upgrade
1. Back up any authorized local cache/history; keep them private.
2. Configure a fresh private `REVIEW_API_TOKEN` and use Bearer authentication for protected API routes.
3. Configure a separate GitHub webhook secret and exact repository owner/name. Never expose the API directly to the Internet.
4. Rebuild Docker Compose or install updated dependencies. Old review policy cache entries are not reused.

## Known limitations
- The historical 21-case offline replay is 58.33% precision, 63.64% recall and 60.87% F1. This does not demonstrate current live-model accuracy or production reliability.
- Live provider and GitHub integration requires authorized credentials and a dedicated test repository; it has not been verified in this release preparation environment.
- Historical database findings remain in Git history; a credential-pattern audit is not proof that all source-derived data is safe.
- No multi-tenant authorization, no guarantee of complete issue detection, and no claim of third-party adoption.

## Verification
Review the final commit's dependency audit, test suite, Docker smoke and independent wheel/source installation checks before tagging or uploading distributables.

## Feedback
Please report reproducible issues, environment details and expected behavior. Do not post private source, credentials, raw review artifacts or sensitive database records.
