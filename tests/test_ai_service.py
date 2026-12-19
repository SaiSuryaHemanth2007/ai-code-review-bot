from unittest.mock import Mock

from backend.services.ai_service import AIService


def create_provider(
    name="TestProvider",
    healthy=True,
    review=None,
):
    provider = Mock()

    provider.provider_name = name
    provider.health_check.return_value = healthy

    if review is None:
        review = {
            "success": True,
            "summary": "Review completed.",
            "issues": [],
        }

    provider.review_code.return_value = review

    return provider


def test_healthy_provider_is_used():
    provider = create_provider()

    service = AIService()
    service.providers = [provider]

    result = service.review_code(
        "print('hello')",
        "python",
    )

    provider.health_check.assert_called_once()
    provider.review_code.assert_called_once()

    assert result["success"] is True
    assert result["provider"] == "TestProvider"


def test_unhealthy_provider_is_skipped():
    unhealthy = create_provider(
        name="UnhealthyProvider",
        healthy=False,
    )

    healthy = create_provider(
        name="HealthyProvider",
        healthy=True,
    )

    service = AIService()
    service.providers = [
        unhealthy,
        healthy,
    ]

    result = service.review_code(
        "print('hello')",
        "python",
    )

    unhealthy.review_code.assert_not_called()
    healthy.review_code.assert_called_once()

    assert result["success"] is True
    assert result["provider"] == "HealthyProvider"


def test_provider_failure_falls_back_to_next_provider():
    first = create_provider(
        name="FirstProvider",
        review={
            "success": False,
            "error": "RATE_LIMIT",
        },
    )

    second = create_provider(
        name="SecondProvider",
        review={
            "success": True,
            "summary": "Fallback review.",
            "issues": [],
        },
    )

    service = AIService()
    service.providers = [
        first,
        second,
    ]

    result = service.review_code(
        "print('hello')",
        "python",
    )

    first.review_code.assert_called_once()
    second.review_code.assert_called_once()

    assert result["success"] is True
    assert result["provider"] == "SecondProvider"


def test_no_healthy_provider_returns_error():
    first = create_provider(
        name="FirstProvider",
        healthy=False,
    )

    second = create_provider(
        name="SecondProvider",
        healthy=False,
    )

    service = AIService()
    service.providers = [
        first,
        second,
    ]

    result = service.review_code(
        "print('hello')",
        "python",
    )

    first.review_code.assert_not_called()
    second.review_code.assert_not_called()

    assert result["success"] is False
    assert result["error"] == "NO_HEALTHY_PROVIDER"

def test_provider_exception_falls_back_to_next_provider():
    first = create_provider(
        name="FirstProvider",
    )
    first.review_code.side_effect = Exception(
        "Temporary provider failure"
    )

    second = create_provider(
        name="SecondProvider",
        review={
            "success": True,
            "summary": "Fallback review.",
            "issues": [],
        },
    )

    service = AIService()
    service.providers = [
        first,
        second,
    ]

    result = service.review_code(
        "print('hello')",
        "python",
    )

    first.review_code.assert_called_once()
    second.review_code.assert_called_once()

    assert result["success"] is True
    assert result["provider"] == "SecondProvider"


def test_invalid_provider_response_falls_back_to_next_provider():
    first = create_provider(
        name="FirstProvider",
        review=None,
    )
    first.review_code.return_value = None

    second = create_provider(
        name="SecondProvider",
        review={
            "success": True,
            "summary": "Fallback review.",
            "issues": [],
        },
    )

    service = AIService()
    service.providers = [
        first,
        second,
    ]

    result = service.review_code(
        "print('hello')",
        "python",
    )

    first.review_code.assert_called_once()
    second.review_code.assert_called_once()

    assert result["success"] is True
    assert result["provider"] == "SecondProvider"


def test_all_providers_fail_returns_last_error():
    first = create_provider(
        name="FirstProvider",
        review={
            "success": False,
            "error": "RATE_LIMIT",
        },
    )

    second = create_provider(
        name="SecondProvider",
        review={
            "success": False,
            "error": "PROVIDER_ERROR",
        },
    )

    service = AIService()
    service.providers = [
        first,
        second,
    ]

    result = service.review_code(
        "print('hello')",
        "python",
    )

    first.review_code.assert_called_once()
    second.review_code.assert_called_once()

    assert result["success"] is False
    assert result["provider"] == "SecondProvider"
    assert result["error"] == "PROVIDER_ERROR"

def test_not_configured_provider_falls_back_to_next_provider():
    first = create_provider(
        name="Gemini",
        review={
            "success": False,
            "error": "NOT_CONFIGURED",
            "issues": [],
        },
    )

    second = create_provider(
        name="Groq",
        review={
            "success": True,
            "summary": "Fallback review.",
            "issues": [],
        },
    )

    service = AIService()
    service.providers = [first, second]

    result = service.review_code(
        "print('hello')",
        "python",
    )

    first.review_code.assert_called_once()
    second.review_code.assert_called_once()

    assert result["success"] is True
    assert result["provider"] == "Groq"


def test_invalid_json_provider_falls_back_to_next_provider():
    first = create_provider(
        name="Gemini",
        review={
            "success": False,
            "error": "INVALID_JSON",
            "issues": [],
        },
    )

    second = create_provider(
        name="Groq",
        review={
            "success": True,
            "summary": "Fallback review.",
            "issues": [],
        },
    )

    service = AIService()
    service.providers = [first, second]

    result = service.review_code(
        "print('hello')",
        "python",
    )

    assert result["success"] is True
    assert result["provider"] == "Groq"

def test_no_providers_configured_returns_error():
    service = AIService()
    service.providers = []

    result = service.review_code(
        "print('hello')",
        "python",
    )

    assert result["success"] is False
    assert result["error"] == "NO_PROVIDER_AVAILABLE"
    assert result["issues"] == []

def test_health_check_exception_skips_provider():
    first = create_provider(
        name="FailingHealthProvider",
    )

    first.health_check.side_effect = Exception(
        "Health check failed"
    )

    second = create_provider(
        name="HealthyProvider",
        healthy=True,
        review={
            "success": True,
            "summary": "Fallback review.",
            "issues": [],
        },
    )

    service = AIService()
    service.providers = [
        first,
        second,
    ]

    result = service.review_code(
        "print('hello')",
        "python",
    )

    first.health_check.assert_called_once()
    first.review_code.assert_not_called()

    second.health_check.assert_called_once()
    second.review_code.assert_called_once()

    assert result["success"] is True
    assert result["provider"] == "HealthyProvider"

def test_review_inline_uses_inline_prompt():
    provider = create_provider(
        name="TestProvider",
    )

    service = AIService()
    service.providers = [provider]

    result = service.review_inline(
        "print('hello')",
        "python",
    )

    provider.health_check.assert_called_once()
    provider.review_code.assert_called_once()

    called_content = provider.review_code.call_args.args[0]

    assert "print('hello')" in called_content
    assert result["success"] is True
    assert result["provider"] == "TestProvider"

def test_available_providers_returns_provider_names():
    first = create_provider(
        name="Gemini",
    )

    second = create_provider(
        name="Groq",
    )

    service = AIService()
    service.providers = [
        first,
        second,
    ]

    result = service.available_providers()

    assert result == [
        "Gemini",
        "Groq",
    ]

def test_no_healthy_providers_returns_explicit_configuration_summary():
    service = AIService()
    service.providers = [create_provider(healthy=False)]
    result = service.review_code("print(1)", "Python")
    assert result["success"] is False
    assert result["error"] == "NO_HEALTHY_PROVIDER"
    assert "GROQ_API_KEY" in result["summary"]
    assert "GEMINI_API_KEY" in result["summary"]
    assert result["issues"] == []


def test_success_with_invalid_issues_falls_back():
    service = AIService()
    broken = create_provider(review={"success": True, "issues": None})
    valid = create_provider(name="Fallback")
    service.providers = [broken, valid]
    result = service.review_code("print(1)", "Python")
    assert result["success"] is True
    assert result["provider"] == "Fallback"


def test_malformed_finding_falls_back_instead_of_scoring():
    service = AIService()
    broken = create_provider(review={
        "success": True, "summary": "Reviewed", "issues": [{"severity": "BOGUS", "comment": "Invalid"}]
    })
    fallback = create_provider(name="Fallback")
    service.providers = [broken, fallback]
    assert service.review_code("print(1)", "Python")["provider"] == "Fallback"
