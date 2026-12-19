# Reproducible offline benchmark

Run `python -m evaluation.cli evaluate --json` from the checkout (or `ai-review-eval evaluate --json` after installation). The replay uses the existing ground-truth JSON and saved findings; no network request or model inference occurs.

Replay on 2026-12-19:

| Metric | Result |
|---|---:|
| Benchmark cases | 21 |
| True positive findings | 7 |
| False positive findings | 5 |
| False negative cases | 4 |
| Precision | 58.33% |
| Recall | 63.64% |
| F1 | 60.87% |

These are detection metrics for one small historical synthetic benchmark; not software test coverage or a claim of real-world accuracy. False positives and missed findings make human review necessary. The original benchmark source files are not committed, so live reruns require the authorized four source files. Use `python evaluation/run_baseline.py --source-dir /path/to/authorized/sources` with provider credentials; output is saved separately as live_findings.json (ignored by Git).

A sample replay: use the committed baseline_findings.json as the CLI input; the report lists detected, missed and false-positive findings with categories and severity. Never execute included or supplied review data.


A live run aborts if any benchmark file cannot be reviewed; it does not produce a new score or overwrite the previous live artifact. Check the command's exit status and artifact timestamp. The live findings and local benchmark source directory are excluded from Docker build context; do not share these artifacts without authorization.

## Independent benchmark and matching improvements

Use `ai-review-eval evaluate --ground-truth ground_truth.json --findings findings.json --json` for an independent, authorized dataset. Case IDs must be unique and every case must declare its expected boolean label. The matcher now uses stable one-to-one maximum-cardinality assignments rather than order-dependent greedy selection. This corrects ambiguous assignment errors without changing similarity thresholds or the saved findings. The 21-case replay retains its prior 7 true positives, 5 false positives and 4 false negatives; model accuracy improvement is not demonstrated by this change. A separately labeled, executable-source-free holdout and live provider runs are needed to measure accuracy changes.

## Installation on Windows and Linux

Python 3.12 or newer is required. From the project checkout:

Windows PowerShell:

    py -3.12 -m venv .venv
    .\.venv\Scripts\python.exe -m pip install .
    .\.venv\Scripts\ai-review-eval.exe evaluate --json

Linux/macOS:

    python3 -m venv .venv
    .venv/bin/python -m pip install .
    .venv/bin/ai-review-eval evaluate --json

The evaluator has no runtime dependencies or credentials. For independent package tests install the wheel or the source archive from a release into a clean virtual environment and execute the CLI outside the checkout. CI verifies these on Linux; external Windows verification is welcome.
