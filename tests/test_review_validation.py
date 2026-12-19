import pytest

from backend.utils.review_validation import is_reusable_review


@pytest.mark.parametrize("issue", [
    {},
    {"comment": "Missing severity"},
    {"severity": "HIGH", "comment": None},
    {"severity": "INVALID", "comment": "Unknown severity"},
    {"severity": "HIGH", "comment": "Finding", "line": 0},
    {"severity": "HIGH", "comment": "Finding", "confidence": 101},
    {"severity": "HIGH", "comment": "Finding", "suggestion": ["invalid"]},
])
def test_malformed_findings_rejected(issue):
    assert not is_reusable_review({"success": True, "summary": "Reviewed", "issues": [issue]})


def test_nullable_metadata_and_empty_issues_accepted():
    assert is_reusable_review({"success": True, "summary": "Clean", "issues": []})
    assert is_reusable_review({
        "success": True,
        "summary": "Reviewed",
        "issues": [{"severity": "LOW", "comment": "Finding", "line": None, "suggestion": None}],
    })


def test_missing_summary_rejected():
    assert not is_reusable_review({"success": True, "issues": []})
