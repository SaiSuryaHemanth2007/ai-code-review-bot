import pytest

from unittest.mock import patch

from backend.services.review_service import ReviewService


@pytest.fixture(autouse=True)
def mock_external_dependencies():
    with patch(
        "backend.services.review_service.history_service.save_review",
        return_value=1,
    ), patch(
        "backend.services.review_service.github_service.upsert_pull_request_comment",
        return_value=None,
    ):
        yield

def test_review_file_calls_ai_on_cache_miss():
    service = ReviewService()

    review = {
        "success": True,
        "summary": "Review completed.",
        "issues": [],
    }

    with patch(
        "backend.services.review_service.get_cached_review",
        return_value=None,
    ), patch(
        "backend.services.review_service.ai_service.review_code",
        return_value=review,
    ) as mock_review, patch(
        "backend.services.review_service.store_review",
    ) as mock_store:

        result = service.review_file(
            "main.py",
            "print('hello')",
            "Python",
        )

    mock_review.assert_called_once_with(
        "print('hello')",
        "Python",
    )

    mock_store.assert_called_once()

    assert result == {
        "filename": "main.py",
        "review": review,
    }


def test_review_file_uses_cached_review_without_ai_call():
    service = ReviewService()

    review = {
        "success": True,
        "summary": "Cached review.",
        "issues": [],
    }

    with patch(
        "backend.services.review_service.get_cached_review",
        return_value=review,
    ), patch(
        "backend.services.review_service.ai_service.review_code",
    ) as mock_review, patch(
        "backend.services.review_service.store_review",
    ) as mock_store:

        result = service.review_file(
            "main.py",
            "print('hello')",
            "Python",
        )

    mock_review.assert_not_called()
    mock_store.assert_not_called()

    assert result == {
        "filename": "main.py",
        "review": review,
    }

def test_filters_builtin_sum_function_false_positive():
    service = ReviewService()

    issue = {
        "category": "Performance",
        "comment": "This function could be simplified using the built-in sum function.",
    }

    assert service._is_false_positive_issue(issue) is True


def test_filters_timing_attack_false_positive():
    service = ReviewService()

    issue = {
        "category": "Security",
        "comment": "The password comparison is vulnerable to timing attacks.",
    }

    assert service._is_false_positive_issue(issue) is True


def test_filters_small_helper_duplication_false_positive():
    service = ReviewService()

    issue = {
        "category": "Maintainability",
        "comment": (
            "The find_user, find_admin, find_moderator, and "
            "find_reviewer functions contain duplicated logic."
        ),
    }

    assert service._is_false_positive_issue(issue) is True

def test_filters_calculate_average_sum_suggestion_false_positive():
    service = ReviewService()

    issue = {
        "category": "Performance",
        "comment": (
            "The calculate_average function can be simplified "
            "using the built-in sum function."
        ),
    }

    assert service._is_false_positive_issue(issue) is True


def test_filters_get_delete_search_helper_duplication_false_positive():
    service = ReviewService()

    issue = {
        "category": "Maintainability",
        "comment": (
            "The get_user, delete_user, and search_user functions "
            "have similar structures and could be refactored "
            "for better maintainability."
        ),
    }

    assert service._is_false_positive_issue(issue) is True

def test_review_pull_request_skips_unsupported_files():
    service = ReviewService()

    files = [
        {
            "filename": "main.py",
            "patch": "@@ -1,1 +1,1 @@\n-print('old')\n+print('new')",
        },
        {
            "filename": "README.txt",
            "patch": "@@ -1,1 +1,1 @@\n-old\n+new",
        },
    ]

    review = {
        "success": True,
        "summary": "Review completed.",
        "issues": [],
    }

    with patch(
        "backend.services.review_service.github_service.get_pull_request_files",
        return_value=files,
    ), patch(
        "backend.services.review_service.get_cached_review",
        return_value=None,
    ), patch(
        "backend.services.review_service.ai_service.review_code",
        return_value=review,
    ) as mock_review, patch(
        "backend.services.review_service.store_review",
    ):

        result = service.review_pull_request(1)

    mock_review.assert_called_once_with(
        "@@ -1,1 +1,1 @@\n-print('old')\n+print('new')",
        "Python",
    )

    assert result["statistics"]["files_reviewed"] == 1

def test_review_pull_request_marks_missing_patch_incomplete():
    service = ReviewService()

    files = [
        {
            "filename": "main.py",
            "patch": "@@ -1,1 +1,1 @@\n-print('old')\n+print('new')",
        },
        {
            "filename": "config.py",
            "patch": None,
        },
    ]

    review = {
        "success": True,
        "summary": "Review completed.",
        "issues": [],
    }

    with patch(
        "backend.services.review_service.github_service.get_pull_request_files",
        return_value=files,
    ), patch(
        "backend.services.review_service.get_cached_review",
        return_value=None,
    ), patch(
        "backend.services.review_service.ai_service.review_code",
        return_value=review,
    ) as mock_review, patch(
        "backend.services.review_service.store_review",
    ):

        result = service.review_pull_request(1)

    mock_review.assert_called_once_with(
        "@@ -1,1 +1,1 @@\n-print('old')\n+print('new')",
        "Python",
    )

    assert result["statistics"]["files_reviewed"] == 1

    assert result["success"] is False
    assert result["quality"] is None
    assert result["statistics"]["files_unavailable"] == 1
    assert "GitHub returned no patch" in result["summary"]

def test_review_pull_request_skips_ignored_files():
    service = ReviewService()

    files = [
        {
            "filename": "main.py",
            "patch": "@@ -1,1 +1,1 @@\n-print('old')\n+print('new')",
        },
        {
            "filename": "__pycache__/cache.py",
            "patch": "@@ -1,1 +1,1 @@\n-old\n+new",
        },
    ]

    review = {
        "success": True,
        "summary": "Review completed.",
        "issues": [],
    }

    with patch(
        "backend.services.review_service.github_service.get_pull_request_files",
        return_value=files,
    ), patch(
        "backend.services.review_service.get_cached_review",
        return_value=None,
    ), patch(
        "backend.services.review_service.ai_service.review_code",
        return_value=review,
    ) as mock_review, patch(
        "backend.services.review_service.store_review",
    ):

        result = service.review_pull_request(1)

    mock_review.assert_called_once_with(
        "@@ -1,1 +1,1 @@\n-print('old')\n+print('new')",
        "Python",
    )

    assert result["statistics"]["files_reviewed"] == 1

def test_review_pull_request_reviews_multiple_supported_files():
    service = ReviewService()

    files = [
        {
            "filename": "main.py",
            "patch": "@@ -1,1 +1,1 @@\n-print('old')\n+print('new')",
        },
        {
            "filename": "app.js",
            "patch": "@@ -1,1 +1,1 @@\n-console.log('old')\n+console.log('new')",
        },
    ]

    review = {
        "success": True,
        "provider": "Groq",
        "summary": "Review completed.",
        "issues": [],
    }

    with patch(
        "backend.services.review_service.github_service.get_pull_request_files",
        return_value=files,
    ), patch(
        "backend.services.review_service.get_cached_review",
        return_value=None,
    ), patch(
        "backend.services.review_service.ai_service.review_code",
        return_value=review,
    ) as mock_review, patch(
        "backend.services.review_service.store_review",
    ):

        result = service.review_pull_request(1)

    assert mock_review.call_count == 2

    mock_review.assert_any_call(
        "@@ -1,1 +1,1 @@\n-print('old')\n+print('new')",
        "Python",
    )

    mock_review.assert_any_call(
        "@@ -1,1 +1,1 @@\n-console.log('old')\n+console.log('new')",
        "JavaScript",
    )

    assert result["statistics"]["files_reviewed"] == 2

def test_review_pull_request_counts_ai_failures():
    service = ReviewService()

    files = [
        {
            "filename": "main.py",
            "patch": "@@ -1,1 +1,1 @@\n-print('old')\n+print('new')",
        },
    ]

    failed_review = {
        "success": False,
        "provider": "Groq",
        "error": "RATE_LIMIT",
        "summary": "AI review failed.",
        "issues": [],
    }

    with patch(
        "backend.services.review_service.github_service.get_pull_request_files",
        return_value=files,
    ), patch(
        "backend.services.review_service.get_cached_review",
        return_value=None,
    ), patch(
        "backend.services.review_service.ai_service.review_code",
        return_value=failed_review,
    ), patch(
        "backend.services.review_service.store_review",
    ):

        result = service.review_pull_request(1)

    assert result["statistics"]["ai_failures"] == 1
    assert result["statistics"]["files_reviewed"] == 0
    assert result["statistics"]["files_attempted"] == 1
    assert result["success"] is False
    assert result["quality"] is None
    assert "Review incomplete" in result["verdict"]
    assert "Review failed:" in result["summary"]

def test_review_pull_request_processes_ai_issues_and_calculates_quality():
    service = ReviewService()

    files = [
        {
            "filename": "main.py",
            "patch": "@@ -1,2 +1,2 @@\n-print('old')\n+password = input('Password: ')\n+print(password)",
        },
    ]

    review = {
        "success": True,
        "provider": "Groq",
        "summary": "A security issue was identified.",
        "issues": [
            {
                "file": "main.py",
                "line": 2,
                "severity": "HIGH",
                "category": "Security",
                "confidence": 90,
                "comment": "Sensitive password input is exposed.",
                "suggestion": "Avoid exposing sensitive credentials.",
                "occurrences": 1,
                "files": ["main.py"],
            }
        ],
    }

    with patch(
        "backend.services.review_service.github_service.get_pull_request_files",
        return_value=files,
    ), patch(
        "backend.services.review_service.get_cached_review",
        return_value=None,
    ), patch(
        "backend.services.review_service.ai_service.review_code",
        return_value=review,
    ), patch(
        "backend.services.review_service.store_review",
    ), patch(
        "backend.services.review_service.github_service.create_inline_review_comment",
    ) as mock_inline_comment, patch(
        "backend.services.review_service.github_service.upsert_pull_request_comment",
    ) as mock_pr_comment, patch(
        "backend.services.review_service.history_service.save_review",
        return_value=1,
    ):

        result = service.review_pull_request(1)

    assert result["statistics"]["files_reviewed"] == 1
    assert result["statistics"]["total_issues"] == 1

    assert result["statistics"]["high"] == 1
    assert result["statistics"]["critical"] == 0
    assert result["statistics"]["medium"] == 0
    assert result["statistics"]["low"] == 0

    assert result["quality"]["score"] < 100
    assert "grade" in result["quality"]
    assert "stars" in result["quality"]

    assert len(result["issues"]) == 1

    issue = result["issues"][0]

    assert issue["file"] == "main.py"
    assert issue["severity"] == "HIGH"
    assert issue["category"] == "Security"
    assert issue["confidence"] == 90

    assert mock_inline_comment.called
    mock_pr_comment.assert_called_once()

def test_review_pull_request_counts_all_severity_levels():
    service = ReviewService()

    files = [
        {
            "filename": "main.py",
            "patch": (
                "@@ -1,4 +1,4 @@\n"
                "-old\n"
                "+critical_change\n"
            ),
        },
    ]

    review = {
        "success": True,
        "provider": "Groq",
        "summary": "Multiple issues found.",
        "issues": [
            {
                "file": "main.py",
                "line": 1,
                "severity": "CRITICAL",
                "category": "Security",
                "confidence": 95,
                "comment": "Critical security issue.",
                "suggestion": "Fix immediately.",
            },
            {
                "file": "main.py",
                "line": 2,
                "severity": "HIGH",
                "category": "Security",
                "confidence": 90,
                "comment": "High severity issue.",
                "suggestion": "Fix this issue.",
            },
            {
                "file": "main.py",
                "line": 3,
                "severity": "MEDIUM",
                "category": "Performance",
                "confidence": 75,
                "comment": "Performance issue.",
                "suggestion": "Optimize this code.",
            },
            {
                "file": "main.py",
                "line": 4,
                "severity": "LOW",
                "category": "Style",
                "confidence": 60,
                "comment": "Minor style issue.",
                "suggestion": "Improve readability.",
            },
        ],
    }

    with patch(
        "backend.services.review_service.github_service.get_pull_request_files",
        return_value=files,
    ), patch(
        "backend.services.review_service.get_cached_review",
        return_value=None,
    ), patch(
        "backend.services.review_service.ai_service.review_code",
        return_value=review,
    ), patch(
        "backend.services.review_service.store_review",
    ), patch(
        "backend.services.review_service.github_service.create_inline_review_comment",
    ), patch(
        "backend.services.review_service.github_service.upsert_pull_request_comment",
    ), patch(
        "backend.services.review_service.history_service.save_review",
        return_value=1,
    ):

        result = service.review_pull_request(1)

    statistics = result["statistics"]

    assert statistics["critical"] == 1
    assert statistics["high"] == 1
    assert statistics["medium"] == 1
    assert statistics["low"] == 1

    assert statistics["total_issues"] == 4
    assert statistics["files_reviewed"] == 1

    assert result["quality"]["score"] < 100
    assert len(result["issues"]) == 4

def test_review_delegates_to_ai_service():
    service = ReviewService()

    with patch(
        "backend.services.review_service.ai_service.review_code",
        return_value={"success": True},
    ) as mock_review:

        result = service.review(
            "print('hello')",
            "Python",
        )

    mock_review.assert_called_once_with(
        "print('hello')",
        "Python",
    )

    assert result == {"success": True}


def test_should_ignore_exact_filename():
    service = ReviewService()

    with patch(
        "backend.services.review_service.IGNORED_FILES",
        {"secret.env"},
    ):
        assert service.should_ignore_file("secret.env") is True


def test_should_ignore_file_with_ignored_suffix():
    service = ReviewService()

    with patch(
        "backend.services.review_service.IGNORED_SUFFIXES",
        {".min.js"},
    ):
        assert service.should_ignore_file("app.min.js") is True


def test_normalize_issue_handles_missing_file_invalid_confidence_and_category():
    service = ReviewService()

    issue = {
        "severity": "high",
        "confidence": "not-a-number",
        "category": "Invalid Category",
    }

    result = service._normalize_issue(
        issue,
        "main.py",
    )

    assert result["file"] == "main.py"
    assert result["severity"] == "HIGH"
    assert result["confidence"] == 50
    assert result["category"] == "Best Practices"


def test_normalize_issue_clamps_confidence():
    service = ReviewService()

    low_issue = {
        "confidence": -50,
    }

    high_issue = {
        "confidence": 500,
    }

    low_result = service._normalize_issue(
        low_issue,
        "main.py",
    )

    high_result = service._normalize_issue(
        high_issue,
        "main.py",
    )

    assert low_result["confidence"] == 0
    assert high_result["confidence"] == 100


def test_review_pull_request_filters_false_positive_issue():
    service = ReviewService()

    files = [
        {
            "filename": "main.py",
            "patch": (
                "@@ -1,1 +1,1 @@\n"
                "-old\n"
                "+new"
            ),
        }
    ]

    review = {
        "success": True,
        "summary": "Review completed.",
        "issues": [
            {
                "file": "main.py",
                "line": 1,
                "severity": "LOW",
                "category": "Performance",
                "confidence": 60,
                "comment": (
                    "This function could be simplified "
                    "using the built-in sum function."
                ),
                "suggestion": "Use sum().",
            }
        ],
    }

    with patch(
        "backend.services.review_service.github_service.get_pull_request_files",
        return_value=files,
    ), patch(
        "backend.services.review_service.get_cached_review",
        return_value=None,
    ), patch(
        "backend.services.review_service.ai_service.review_code",
        return_value=review,
    ), patch(
        "backend.services.review_service.store_review",
    ), patch(
        "backend.services.review_service.github_service.create_inline_review_comment",
    ) as mock_inline:

        result = service.review_pull_request(1)

    assert result["issues"] == []
    assert result["statistics"]["total_issues"] == 0
    mock_inline.assert_not_called()


def test_review_pull_request_handles_file_review_exception():
    service = ReviewService()

    files = [
        {
            "filename": "main.py",
            "patch": (
                "@@ -1,1 +1,1 @@\n"
                "-old\n"
                "+new"
            ),
        }
    ]

    with patch(
        "backend.services.review_service.github_service.get_pull_request_files",
        return_value=files,
    ), patch(
        "backend.services.review_service.ReviewService.review_file",
        side_effect=RuntimeError("review failed"),
    ):

        result = service.review_pull_request(1)

    assert result["statistics"]["ai_failures"] == 1
    assert result["statistics"]["files_reviewed"] == 0
    assert result["statistics"]["files_attempted"] == 1
    assert result["success"] is False
    assert result["quality"] is None
    assert "Review incomplete" in result["verdict"]
    assert "Review failed:" in result["summary"]


def test_review_pull_request_skips_invalid_inline_issue():
    service = ReviewService()

    files = [
        {
            "filename": "main.py",
            "patch": (
                "@@ -1,1 +1,1 @@\n"
                "-old\n"
                "+new"
            ),
        }
    ]

    review = {
        "success": True,
        "summary": "Invalid issue.",
        "issues": [
            {
                "file": "main.py",
                "line": None,
                "severity": "HIGH",
                "category": "Security",
                "confidence": 90,
                "comment": "Security issue.",
            }
        ],
    }

    with patch(
        "backend.services.review_service.github_service.get_pull_request_files",
        return_value=files,
    ), patch(
        "backend.services.review_service.get_cached_review",
        return_value=None,
    ), patch(
        "backend.services.review_service.ai_service.review_code",
        return_value=review,
    ), patch(
        "backend.services.review_service.store_review",
    ), patch(
        "backend.services.review_service.github_service.create_inline_review_comment",
    ) as mock_inline:

        result = service.review_pull_request(1)

    assert len(result["issues"]) == 1
    mock_inline.assert_not_called()


def test_review_pull_request_handles_inline_comment_failure():
    service = ReviewService()

    files = [
        {
            "filename": "main.py",
            "patch": (
                "@@ -1,1 +1,1 @@\n"
                "-old\n"
                "+new"
            ),
        }
    ]

    review = {
        "success": True,
        "summary": "Security issue.",
        "issues": [
            {
                "file": "main.py",
                "line": 1,
                "severity": "HIGH",
                "category": "Security",
                "confidence": 90,
                "comment": "Security issue.",
            }
        ],
    }

    with patch(
        "backend.services.review_service.github_service.get_pull_request_files",
        return_value=files,
    ), patch(
        "backend.services.review_service.get_cached_review",
        return_value=None,
    ), patch(
        "backend.services.review_service.ai_service.review_code",
        return_value=review,
    ), patch(
        "backend.services.review_service.store_review",
    ), patch(
        "backend.services.review_service.github_service.create_inline_review_comment",
        side_effect=RuntimeError("GitHub failed"),
    ), patch(
        "backend.services.review_service.github_service.upsert_pull_request_comment",
    ):

        result = service.review_pull_request(1)

    assert len(result["issues"]) == 1
    assert result["statistics"]["total_issues"] == 1

def test_review_pull_request_returns_looks_good_verdict():
    service = ReviewService()

    files = [
        {
            "filename": "main.py",
            "patch": (
                "@@ -1,1 +1,1 @@\n"
                "-old\n"
                "+new"
            ),
        }
    ]

    review = {
        "success": True,
        "provider": "Groq",
        "summary": "Minor issues found.",
        "issues": [
            {
                "file": "main.py",
                "line": 1,
                "severity": "HIGH",
                "category": "Security",
                "confidence": 90,
                "comment": "Potential security issue.",
            },
            {
                "file": "main.py",
                "line": 1,
                "severity": "HIGH",
                "category": "Security",
                "confidence": 90,
                "comment": "Potential security issue.",
            },
        ],
    }

    with patch(
        "backend.services.review_service.github_service.get_pull_request_files",
        return_value=files,
    ), patch(
        "backend.services.review_service.get_cached_review",
        return_value=None,
    ), patch(
        "backend.services.review_service.ai_service.review_code",
        return_value=review,
    ), patch(
        "backend.services.review_service.store_review",
    ), patch(
        "backend.services.review_service.github_service.create_inline_review_comment",
    ), patch(
        "backend.services.review_service.github_service.upsert_pull_request_comment",
    ):

        result = service.review_pull_request(1)

    assert result["verdict"] == "✅ Looks Good"


def test_review_pull_request_returns_review_required_verdict():
    service = ReviewService()

    files = [
        {
            "filename": "main.py",
            "patch": (
                "@@ -1,1 +1,1 @@\n"
                "-old\n"
                "+new"
            ),
        }
    ]

    review = {
        "success": True,
        "provider": "Groq",
        "summary": "Serious issue.",
        "issues": [
            {
                "file": "main.py",
                "line": 1,
                "severity": "HIGH",
                "category": "Security",
                "confidence": 90,
                "comment": "Potential security issue.",
            },
            {
                "file": "main.py",
                "line": 1,
                "severity": "HIGH",
                "category": "Security",
                "confidence": 90,
                "comment": "Potential security issue.",
            },
            {
                "file": "main.py",
                "line": 1,
                "severity": "HIGH",
                "category": "Security",
                "confidence": 90,
                "comment": "Potential security issue.",
            },
        ],
    }

    with patch(
        "backend.services.review_service.github_service.get_pull_request_files",
        return_value=files,
    ), patch(
        "backend.services.review_service.get_cached_review",
        return_value=None,
    ), patch(
        "backend.services.review_service.ai_service.review_code",
        return_value=review,
    ), patch(
        "backend.services.review_service.store_review",
    ), patch(
        "backend.services.review_service.github_service.create_inline_review_comment",
    ), patch(
        "backend.services.review_service.github_service.upsert_pull_request_comment",
    ):

        result = service.review_pull_request(1)

    assert result["verdict"] == "⚠️ Review Required"


def test_review_pull_request_returns_needs_improvement_verdict():
    service = ReviewService()

    files = [
        {
            "filename": "main.py",
            "patch": (
                "@@ -1,1 +1,1 @@\n"
                "-old\n"
                "+new"
            ),
        }
    ]

    review = {
        "success": True,
        "provider": "Groq",
        "summary": "Critical issue.",
        "issues": [
            {
                "file": "main.py",
                "line": 1,
                "severity": "HIGH",
                "category": "Security",
                "confidence": 90,
                "comment": "Potential security issue.",
            },
            {
                "file": "main.py",
                "line": 2,
                "severity": "HIGH",
                "category": "Security",
                "confidence": 90,
                "comment": "Potential security issue.",
            },
            {
                "file": "main.py",
                "line": 3,
                "severity": "HIGH",
                "category": "Security",
                "confidence": 90,
                "comment": "Potential security issue.",
            },
            {
                "file": "main.py",
                "line": 4,
                "severity": "HIGH",
                "category": "Security",
                "confidence": 90,
                "comment": "Potential security issue.",
            },
            {
                "file": "main.py",
                "line": 5,
                "severity": "HIGH",
                "category": "Security",
                "confidence": 90,
                "comment": "Potential security issue.",
            },
            {
                "file": "main.py",
                "line": 6,
                "severity": "HIGH",
                "category": "Security",
                "confidence": 90,
                "comment": "Potential security issue.",
            },
        ],
    }

    with patch(
        "backend.services.review_service.github_service.get_pull_request_files",
        return_value=files,
    ), patch(
        "backend.services.review_service.get_cached_review",
        return_value=None,
    ), patch(
        "backend.services.review_service.ai_service.review_code",
        return_value=review,
    ), patch(
        "backend.services.review_service.store_review",
    ), patch(
        "backend.services.review_service.github_service.create_inline_review_comment",
    ), patch(
        "backend.services.review_service.github_service.upsert_pull_request_comment",
    ):

        result = service.review_pull_request(1)

    assert result["verdict"] == "❌ Changes Required"

def test_cached_failure_is_retried_and_recovered_review_is_saved():
    service = ReviewService()
    failed = {"success": False, "error": "NO_HEALTHY_PROVIDER", "issues": []}
    recovered = {"success": True, "summary": "Reviewed", "issues": []}
    with patch(
        "backend.services.review_service.get_cached_review", return_value=failed
    ), patch(
        "backend.services.review_service.ai_service.review_code", side_effect=[failed, recovered]
    ) as provider, patch("backend.services.review_service.store_review") as store:
        assert service.review_file("main.py", "+print(1)", "Python")["review"] == failed
        store.assert_not_called()
        assert service.review_file("main.py", "+print(1)", "Python")["review"] == recovered
        assert provider.call_count == 2
        store.assert_called_once()


def test_partial_review_is_not_scored_or_saved():
    service = ReviewService()
    files = [
        {"filename": "ok.py", "patch": "+print(1)"},
        {"filename": "failed.py", "patch": "+print(2)"},
    ]

    def review(filename, patch, language):
        return {"filename": filename, "review": {
            "success": filename == "ok.py",
            "summary": "Reviewed" if filename == "ok.py" else "Provider unavailable",
            "issues": [],
        }}

    with patch("backend.services.review_service.github_service.get_pull_request_files", return_value=files), patch.object(
        service, "review_file", side_effect=review
    ), patch("backend.services.review_service.history_service.save_review") as save, patch(
        "backend.services.review_service.github_service.upsert_pull_request_comment"
    ) as comment:
        result = service.review_pull_request(42)
    assert result["success"] is False
    assert result["quality"] is None
    assert result["statistics"]["files_reviewed"] == 1
    assert result["statistics"]["files_attempted"] == 2
    assert "Quality Score: Not available" in result["summary"]
    assert "Provider unavailable" in result["summary"]
    assert "Excellent" not in result["summary"]
    save.assert_not_called()
    comment.assert_called_once()
    assert "Review incomplete" in comment.call_args.args[1]


def test_no_eligible_files_are_not_scored_or_saved():
    with patch("backend.services.review_service.github_service.get_pull_request_files", return_value=[
        {"filename": "README.md", "patch": "+text"}
    ]), patch("backend.services.review_service.history_service.save_review") as save:
        result = ReviewService().review_pull_request(42)
    assert result["success"] is False
    assert result["quality"] is None
    assert result["statistics"]["files_reviewed"] == 0
    assert result["statistics"]["files_skipped"] == 1
    assert "No eligible files" in result["verdict"]
    save.assert_not_called()


def test_review_uses_actual_filename_and_keeps_nullable_suggestion():
    service = ReviewService()
    issue = {
        "file": "other.py", "line": 2, "severity": "HIGH",
        "comment": "Potential problem.", "suggestion": None,
    }
    review = {"success": True, "summary": "Reviewed", "issues": [issue]}
    with patch("backend.services.review_service.github_service.get_pull_request_files", return_value=[
        {"filename": "actual.py", "patch": "@@ -1,2 +1,2 @@\n old\n-old2\n+new2"}
    ]), patch.object(service, "review_file", return_value={"filename": "actual.py", "review": review}), patch(
        "backend.services.review_service.github_service.create_inline_review_comment"
    ) as inline:
        result = service.review_pull_request(42)
    assert result["success"] is True
    assert result["issues"][0]["file"] == "actual.py"
    assert result["issues"][0]["suggestion"] is None
    assert issue["file"] == "other.py"
    assert inline.call_args.kwargs["file_path"] == "actual.py"


def test_outside_diff_finding_not_relocated():
    service = ReviewService()
    issue = {"line": 90, "severity": "LOW", "comment": "Potential problem."}
    review = {"success": True, "summary": "Reviewed", "issues": [issue]}
    with patch("backend.services.review_service.github_service.get_pull_request_files", return_value=[
        {"filename": "actual.py", "patch": "@@ -1 +1 @@\n-old\n+new"}
    ]), patch.object(service, "review_file", return_value={"filename": "actual.py", "review": review}), patch(
        "backend.services.review_service.github_service.create_inline_review_comment"
    ) as inline:
        result = service.review_pull_request(42)
    assert result["issues"][0]["line"] == 90
    inline.assert_not_called()
