import copy
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("product_model_evaluation", ROOT / "scripts/evaluate_results.py")
CHECK = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(CHECK)
FIXTURE = ROOT / "tests/fixtures"


class CaptureEvaluation(unittest.TestCase):
    def setUp(self):
        self.suite = json.loads((FIXTURE / "suite.json").read_text(encoding="utf-8"))
        self.run = json.loads((FIXTURE / "baseline.json").read_text(encoding="utf-8"))

    def evaluate(self):
        return CHECK.evaluate(self.suite, [self.run])

    def test_accepted_fixture_keeps_unknown_metrics_unknown(self):
        result = self.evaluate()
        self.assertEqual(result["status"], "pass")
        self.assertEqual(result["runs"][0]["cases_passed"], 4)
        self.assertIsNone(result["runs"][0]["latency_ms"]["mean"])
        self.assertEqual(result["runs"][0]["cost_usd"]["observed_count"], 0)
        self.assertIn("provider-call authenticity", result["unverified"])

    def test_valid_json_with_invented_fact_fails(self):
        self.run["observations"][0]["output"]["years"] = 7
        result = self.evaluate()
        self.assertEqual(result["status"], "fail")
        self.assertEqual(result["runs"][0]["case_pass_rate"], 0.75)

    def test_boolean_cannot_impersonate_numeric_fact(self):
        case = self.suite["cases"][0]
        case["expected_output"]["years"] = 1
        self.run["suite_sha256"] = CHECK.digest(self.suite)
        self.run["observations"][0]["output"]["years"] = True
        self.assertEqual(self.evaluate()["status"], "fail")

    def test_extra_fact_is_not_ignored(self):
        self.run["observations"][0]["output"]["degree"] = "Invented degree"
        self.assertEqual(self.evaluate()["status"], "fail")

    def test_timeout_remains_in_denominator(self):
        self.run["observations"][0]["status"] = "timeout"
        self.run["observations"][0]["output"] = None
        result = self.evaluate()
        self.assertEqual(result["runs"][0]["cases_attempted"], 4)
        self.assertEqual(result["runs"][0]["cases_passed"], 3)

    def test_missing_case_is_unavailable_not_better_score(self):
        self.run["observations"].pop()
        with self.assertRaises(CHECK.InputError):
            self.evaluate()

    def test_stale_suite_and_configuration_are_rejected(self):
        for field in ("suite_sha256", "configuration_sha256"):
            with self.subTest(field=field):
                run = copy.deepcopy(self.run)
                run[field] = "0" * 64
                with self.assertRaises(CHECK.InputError):
                    CHECK.evaluate(self.suite, [run])

    def test_duplicate_case_or_run_is_not_an_independent_trial(self):
        duplicate = copy.deepcopy(self.run)
        with self.assertRaises(CHECK.InputError):
            CHECK.evaluate(self.suite, [self.run, duplicate])
        self.run["observations"].append(copy.deepcopy(self.run["observations"][0]))
        with self.assertRaises(CHECK.InputError):
            self.evaluate()

    def test_capture_reuse_across_renamed_runs_is_rejected(self):
        other = copy.deepcopy(self.run)
        other["run_id"] = "renamed-copy"
        with self.assertRaises(CHECK.InputError):
            CHECK.evaluate(self.suite, [self.run, other])

    def test_required_measurement_missing_blocks_acceptance(self):
        self.suite["acceptance"]["max_latency_ms"] = 100
        self.run["suite_sha256"] = CHECK.digest(self.suite)
        result = self.evaluate()
        self.assertEqual(result["status"], "unavailable")
        self.assertEqual(len(result["runs"][0]["missing_required_measurements"]), 4)

    def test_boolean_or_nonfinite_measurements_are_invalid(self):
        for value in (True, float("nan"), float("inf"), -1):
            with self.subTest(value=value):
                self.run["observations"][0]["latency_ms"] = value
                with self.assertRaises(CHECK.InputError):
                    self.evaluate()

    def test_declared_resource_gate_can_fail(self):
        self.suite["acceptance"]["max_latency_ms"] = 100
        self.run["suite_sha256"] = CHECK.digest(self.suite)
        for item in self.run["observations"]:
            item["latency_ms"] = 10
        self.run["observations"][0]["latency_ms"] = 101
        result = self.evaluate()
        self.assertEqual(result["status"], "fail")
        self.assertEqual(result["runs"][0]["cases_passed"], 4)
        self.assertEqual(len(result["runs"][0]["resource_failures"]), 1)

    def test_quality_allowance_does_not_weaken_hard_resource_limit(self):
        self.suite["acceptance"] = {"minimum_case_pass_rate": 0.5, "max_cost_usd_per_case": 0.01}
        self.run["suite_sha256"] = CHECK.digest(self.suite)
        for item in self.run["observations"]:
            item["cost_usd"] = 0.005
        self.run["observations"][0]["cost_usd"] = 0.02
        self.assertEqual(self.evaluate()["status"], "fail")

    def test_numeric_overflow_in_json_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "overflow.json"
            path.write_text('{"value":1e9999}', encoding="utf-8")
            with self.assertRaises(CHECK.InputError):
                CHECK.read_json(path)

    def assert_cli_invalid_enum(self, location, field):
        script = ROOT / "scripts/evaluate_results.py"
        with tempfile.TemporaryDirectory() as tmp:
            suite_path, run_path = Path(tmp) / "suite.json", Path(tmp) / "run.json"
            for value in ([], {}, True, None, 7, "unsupported"):
                with self.subTest(location=location, field=field, value=value):
                    suite, run = copy.deepcopy(self.suite), copy.deepcopy(self.run)
                    target = suite["cases"][0] if location == "suite" else run["observations"][0]
                    target[field] = value
                    run["suite_sha256"] = CHECK.digest(suite)
                    with self.assertRaises(CHECK.InputError):
                        CHECK.evaluate(suite, [run])
                    suite_path.write_text(json.dumps(suite), encoding="utf-8")
                    run_path.write_text(json.dumps(run), encoding="utf-8")
                    result = subprocess.run([sys.executable, "-I", str(script), str(suite_path), str(run_path)], capture_output=True, text=True)
                    self.assertEqual(result.returncode, 2, result.stderr)
                    output = json.loads(result.stdout)
                    self.assertEqual(output["status"], "unavailable")
                    self.assertIn(field, output["reason"])
                    self.assertNotIn("Traceback", result.stderr)

    def test_cli_malformed_case_kind_is_unavailable(self):
        self.assert_cli_invalid_enum("suite", "kind")

    def test_cli_malformed_expected_status_is_unavailable(self):
        self.assert_cli_invalid_enum("suite", "expected_status")

    def test_cli_malformed_observed_status_is_unavailable(self):
        self.assert_cli_invalid_enum("run", "status")

    def test_cli_excessive_json_nesting_is_unavailable(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "nested.json"
            path.write_text('{"format_version":1,"unused":' + "[" * 10000 + "0" + "]" * 10000 + "}", encoding="utf-8")
            for suite_path, run_path in ((path, FIXTURE / "baseline.json"), (FIXTURE / "suite.json", path)):
                with self.subTest(suite=suite_path.name, run=run_path.name):
                    result = subprocess.run([sys.executable, "-I", str(ROOT / "scripts/evaluate_results.py"), str(suite_path), str(run_path)], capture_output=True, text=True)
                    self.assertEqual(result.returncode, 2, result.stderr)
                    output = json.loads(result.stdout)
                    self.assertEqual(output["status"], "unavailable")
                    self.assertIn("nesting", output["reason"])
                    self.assertNotIn("Traceback", result.stderr)

    def test_cli_pass_failure_and_bad_evidence(self):
        script = ROOT / "scripts/evaluate_results.py"
        valid = subprocess.run([sys.executable, "-I", str(script), str(FIXTURE / "suite.json"), str(FIXTURE / "baseline.json")], capture_output=True, text=True)
        self.assertEqual(valid.returncode, 0, valid.stderr)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "run.json"
            self.run["observations"][0]["output"]["years"] = 9
            path.write_text(json.dumps(self.run), encoding="utf-8")
            failed = subprocess.run([sys.executable, "-I", str(script), str(FIXTURE / "suite.json"), str(path)], capture_output=True, text=True)
            self.assertEqual(failed.returncode, 1)
            path.write_text('{"format_version":1,"format_version":1}', encoding="utf-8")
            unavailable = subprocess.run([sys.executable, "-I", str(script), str(FIXTURE / "suite.json"), str(path)], capture_output=True, text=True)
            self.assertEqual(unavailable.returncode, 2)
            self.assertNotIn("Traceback", unavailable.stderr)


if __name__ == "__main__":
    unittest.main()
