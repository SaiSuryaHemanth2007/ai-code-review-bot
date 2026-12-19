from pydantic import BaseModel


class ReviewStatistics(BaseModel):
    review_duration_seconds: float

    files_reviewed: int
    files_attempted: int | None = None
    files_skipped: int
    files_unavailable: int = 0

    ai_requests: int
    ai_failures: int

    # Cache statistics
    cache_hits: int
    cache_misses: int
    cache_hit_rate: float
    cache_size: int

    total_issues: int

    critical: int
    high: int
    medium: int
    low: int

    average_issues_per_file: float