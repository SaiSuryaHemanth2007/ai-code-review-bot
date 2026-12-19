# Release readiness checklist

Before tagging a release:

- Review passing unit, integration, Docker smoke and offline evaluation results on the exact release commit.
- Review dependency audit findings against current advisories; resolve actionable issues before tagging.
- Confirm API bearer authentication and webhook signature verification, including debug mode.
- Test live Groq/Gemini (as configured) and GitHub integration on an authorized disposable repository; do not send private source to unapproved providers.
- Review retained historical database snapshots and assess source authorization; never treat pattern scanning alone as proof that no sensitive data exists.
- Confirm a clean install of both the server and offline-only wheel. Keep the offline benchmark's saved findings separate from live inference metrics.
- Synchronize version metadata and changelog, verify the intended wheel and source distribution, and obtain maintainer approval before creating a GitHub release or publishing to PyPI.

The current offline replay reports 21 historical cases, 58.33% precision, 63.64% recall and 60.87% F1. It does not validate live model quality. Production deployment needs an authenticated, rate-limited HTTPS gateway and a single authorized repository; the app is not a multi-tenant service.
