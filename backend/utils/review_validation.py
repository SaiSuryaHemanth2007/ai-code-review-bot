"""Validate untrusted provider output before scoring, posting or caching."""

from pydantic import ValidationError

from backend.schemas.review_common import ReviewIssue


def is_reusable_review(review: object) -> bool:
    """Require an explicit successful review with meaningful, valid findings."""
    if not isinstance(review, dict) or review.get("success") is not True:
        return False
    summary = review.get("summary")
    issues = review.get("issues")
    if not isinstance(summary, str) or not summary.strip() or not isinstance(issues, list):
        return False
    for issue in issues:
        if not isinstance(issue, dict):
            return False
        try:
            parsed = ReviewIssue.model_validate(issue, strict=True)
        except ValidationError:
            return False
        if (
            not parsed.comment or not parsed.comment.strip()
            or not parsed.severity
            or parsed.severity.upper() not in {"CRITICAL", "HIGH", "MEDIUM", "LOW"}
        ):
            return False
    return True
