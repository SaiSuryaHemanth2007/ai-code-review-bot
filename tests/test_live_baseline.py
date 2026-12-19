from unittest.mock import patch

import pytest

from evaluation import run_baseline


def test_live_benchmark_does_not_score_or_save_partial_reviews():
    with patch.object(run_baseline, "load_source_files", return_value=[
        ("first.py", "Python", "print(1)"),
        ("second.py", "Python", "print(2)"),
    ]), patch.object(run_baseline.ai_service, "review_code", side_effect=[
        {"success": True, "summary": "Reviewed", "issues": []},
        {"success": False, "issues": []},
    ]), patch.object(run_baseline, "load_ground_truth", return_value=[]), patch(
        "sys.argv", ["run_baseline", "--source-dir", "synthetic"]
    ), patch.object(run_baseline, "save_raw_findings") as save, patch.object(
        run_baseline, "evaluate"
    ) as score:
        with pytest.raises(RuntimeError, match="Live benchmark incomplete"):
            run_baseline.main()
    save.assert_not_called()
    score.assert_not_called()
