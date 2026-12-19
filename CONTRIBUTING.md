# Contributing

Contributions to AI Code Review Bot are welcome. Start with an issue explaining a reproducible problem or improvement, especially before larger changes.

1. Fork and clone the repository, create a feature branch, and follow the README setup.
2. Run `python -m pytest tests/` from the repository root. Add a regression test for fixes.
3. Run `python -m evaluation.cli evaluate` to replay the saved benchmark without an API key.
4. Submit a focused PR with the issue link, motivation, test results, and limitations.
5. Disclose AI-assisted contributions when required by the maintainers and verify every change yourself.

Never commit tokens, real private diffs, review databases, or customer data. Use synthetic fixtures. Do not execute code supplied by an untrusted PR. Report vulnerabilities privately (see SECURITY.md).

Good first contributions: improve reproducible docs, add evaluator fixtures, extend false-positive regression cases, and improve provider error handling. Your code must be compatible with the MIT license; by contributing you agree to license it under MIT.
