"""Replay saved review findings offline; no API keys or network required."""
import argparse
import json
from pathlib import Path

from evaluation.evaluator import evaluate, load_ground_truth, print_report

BASELINE = Path(__file__).resolve().parent / "reports" / "baseline_findings.json"


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["evaluate"])
    parser.add_argument("--findings", type=Path, default=BASELINE)
    parser.add_argument("--json", action="store_true", help="Output machine-readable metrics")
    args = parser.parse_args(argv)
    try:
        findings = json.loads(args.findings.read_text(encoding="utf-8"))
        if not isinstance(findings, list) or not all(isinstance(item, dict) for item in findings):
            raise ValueError("Findings must be a JSON array of objects")
        result = evaluate(load_ground_truth(), findings)
    except (OSError, ValueError, TypeError) as exc:
        parser.error(str(exc))
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print_report(result)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
