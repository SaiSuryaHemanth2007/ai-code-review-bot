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


class IndependentBenchmarkTest(unittest.TestCase):
    def test_custom_ground_truth(self):
        with tempfile.TemporaryDirectory() as tmp:
            truth, findings = Path(tmp)/"truth.json", Path(tmp)/"findings.json"
            truth.write_text(json.dumps({"cases": [{"id": "A", "file": "sample.py", "category": "Correctness", "description": "Division by zero", "expected": True}]}))
            findings.write_text(json.dumps([{"file": "sample.py", "category": "Correctness", "comment": "Division by zero"}]))
            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                self.assertEqual(main(["evaluate", "--ground-truth", str(truth), "--findings", str(findings), "--json"]), 0)
            self.assertEqual(json.loads(output.getvalue())["true_positive"], 1)

    def test_duplicate_case_id_rejected(self):
        from evaluation.evaluator import load_ground_truth
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/"truth.json"
            case = {"id":"A","file":"sample.py","category":"Correctness","description":"Division by zero","expected":True}
            path.write_text(json.dumps({"cases":[case,case]}))
            with self.assertRaisesRegex(ValueError, "unique"):
                load_ground_truth(path)
