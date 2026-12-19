# Changelog

## 1.1.0 (release candidate; not yet published)
- Improve evaluation matching reproducibility, support independently supplied ground truth, and verify both wheel and source distribution.
- Require a separate API bearer token, enforce webhook signatures in debug mode and fail closed when repository configuration is missing.
- Pin the tested Gemini SDK version, update four vulnerable dependencies identified by CI, add dependency vulnerability auditing and exclude local secret/database sidecar files.
- Complete MIT license; reject malformed findings, protect raw provider responses, and report missing patches as incomplete.
- Report failed and partial reviews without a misleading quality score; retry failures and version cache reuse by review policy.
- Isolate webhook test settings, abort incomplete live evaluations and add a credential-free Docker smoke test.
- Add installable, offline benchmark evaluation CLI and reproducible saved-baseline workflow.
- Add contributor, security, architecture, API and release documentation.
- Add local Docker Compose quick start and clean CI checks.
- Restrict remote review workflow to local verification rather than silently triggering a hosted service.
- Add prompt-injection guidance and regression tests; harden repository matching for webhooks.
- Improve startup without provider credentials.

## 1.0.0 — 2026-07-31
- First tagged release: multi-provider PR review, inline feedback, caching, monitoring and automated testing.
