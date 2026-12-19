from backend.utils.review_cache import (
    clear_cache,
    generate_cache_key,
    get_cached_review,
    get_cache_statistics,
    store_review,
)


def test_same_patch_and_language_generate_same_cache_key():
    key1 = generate_cache_key(
        "print('hello')",
        "python",
    )

    key2 = generate_cache_key(
        "print('hello')",
        "python",
    )

    assert key1 == key2


def test_different_patch_generates_different_cache_key():
    key1 = generate_cache_key(
        "print('hello')",
        "python",
    )

    key2 = generate_cache_key(
        "print('world')",
        "python",
    )

    assert key1 != key2


def test_different_language_generates_different_cache_key():
    key1 = generate_cache_key(
        "print('hello')",
        "python",
    )

    key2 = generate_cache_key(
        "print('hello')",
        "javascript",
    )

    assert key1 != key2


def test_cache_miss_is_counted():
    clear_cache()

    key = generate_cache_key(
        "missing review",
        "python",
    )

    assert get_cached_review(key) is None

    stats = get_cache_statistics()

    assert stats["cache_hits"] == 0
    assert stats["cache_misses"] == 1
    assert stats["cache_hit_rate"] == 0.0


def test_cache_hit_is_counted():
    clear_cache()

    key = generate_cache_key(
        "cached review",
        "python",
    )

    review = {
        "success": True,
        "summary": "Cached Review",
        "issues": [],
    }

    store_review(key, review)

    assert get_cached_review(key) == review

    stats = get_cache_statistics()

    assert stats["cache_hits"] == 1
    assert stats["cache_misses"] == 0
    assert stats["cache_hit_rate"] == 100.0


def test_cache_hit_rate_is_calculated_correctly():
    clear_cache()

    key = generate_cache_key(
        "hit review",
        "python",
    )

    store_review(
        key,
        {
            "success": True,
            "summary": "Review",
            "issues": [],
        },
    )

    get_cached_review(key)
    get_cached_review(key)

    missing_key = generate_cache_key(
        "missing review",
        "python",
    )

    get_cached_review(missing_key)

    stats = get_cache_statistics()

    assert stats["cache_hits"] == 2
    assert stats["cache_misses"] == 1
    assert stats["cache_hit_rate"] == 66.67


def test_clear_cache_resets_statistics():
    clear_cache()

    key = generate_cache_key(
        "temporary review",
        "python",
    )

    store_review(
        key,
        {
            "success": True,
            "summary": "Temporary",
            "issues": [],
        },
    )

    get_cached_review(key)

    assert get_cache_statistics()["cache_hits"] == 1

    clear_cache()

    stats = get_cache_statistics()

    assert stats["cache_hits"] == 0
    assert stats["cache_misses"] == 0
    assert stats["cache_hit_rate"] == 0.0

def test_policy_version_and_repository_change_cache_key(monkeypatch):
    import hashlib
    from backend.utils import review_cache

    patch = "+print(1)"
    language = "Python"
    old_key = hashlib.sha256(f"{language}:{patch}".encode()).hexdigest()
    current = generate_cache_key(patch, language)
    assert current != old_key
    monkeypatch.setattr(review_cache, "REVIEW_POLICY_VERSION", "next-policy")
    next_key = generate_cache_key(patch, language)
    assert next_key != current
    monkeypatch.setattr(review_cache.settings, "GITHUB_REPOSITORY", "different-repository")
    assert generate_cache_key(patch, language) != next_key


def test_failed_and_legacy_entries_are_not_reused(tmp_path, monkeypatch):
    from backend.utils import review_cache
    from backend.utils.cache_db import CacheDatabase

    db = CacheDatabase(tmp_path / "cache.db")
    monkeypatch.setattr(review_cache, "cache_db", db)
    key = generate_cache_key("+print(1)", "Python")
    failure = {"success": False, "issues": [], "error": "RATE_LIMIT"}
    store_review(key, failure)
    assert db.get_review(key) is None
    db.store_review(key, failure)
    assert get_cached_review(key) is None
    db.store_review(key, {"summary": "old review", "issues": []})
    assert get_cached_review(key) is None
    good = {"success": True, "issues": [], "summary": "Reviewed"}
    store_review(key, good)
    assert get_cached_review(key) == good


def test_malformed_success_is_never_cached(tmp_path, monkeypatch):
    from backend.utils import review_cache
    from backend.utils.cache_db import CacheDatabase

    db = CacheDatabase(tmp_path / "cache.db")
    monkeypatch.setattr(review_cache, "cache_db", db)
    key = generate_cache_key("+print(1)", "Python")
    invalid = {"success": True, "summary": "Reviewed", "issues": [{}]}
    store_review(key, invalid)
    assert db.get_review(key) is None
    db.store_review(key, invalid)
    assert get_cached_review(key) is None
