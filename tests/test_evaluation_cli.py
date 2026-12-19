import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path
from evaluation.cli import main

class EvaluationCLITest(unittest.TestCase):
    def test_saved_baseline_json(self):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            self.assertEqual(main(["evaluate", "--json"]), 0)
        result = json.loads(output.getvalue())
        self.assertGreater(result["total_cases"], 0)
        self.assertGreater(result["true_positive"], 0)

    def test_invalid_findings_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "bad.json"
            path.write_text("{}")
            with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as err:
                main(["evaluate", "--findings", str(path)])
            self.assertEqual(err.exception.code, 2)

if __name__ == "__main__":
    unittest.main()
