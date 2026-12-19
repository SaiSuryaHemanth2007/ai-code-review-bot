# AI Code Review Bot — offline evaluator

Dependency-free Python 3.12+ command-line evaluator for saved AI code review findings. This package does **not** install or run the GitHub review server and does not contact an AI provider.

Install from a local release checkout:

    python -m pip install .
    ai-review-eval evaluate --json

To evaluate your own authorized synthetic benchmark and model findings:

    ai-review-eval evaluate --ground-truth ground_truth.json --findings findings.json --json

Ground truth is an object with a `cases` array. Each case has a unique string ID, file, category, description, and boolean expected; expected severity is optional. Findings are an array of objects containing file, comment, suggestion, category and severity.

Detection and classification are measured separately. Matching uses deterministic token similarity and one-to-one assignments, not semantic proof. The bundled replay is a small historical saved benchmark, not a live AI performance measurement. Do not execute benchmark source or inference output.

[Source, issues, contribution and full server documentation](https://github.com/SaiSuryaHemanth2007/ai-code-review-bot) | MIT license.
