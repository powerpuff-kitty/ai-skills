import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "check_replay_traces.py"
spec = importlib.util.spec_from_file_location("evidence_checker", SCRIPT)
checker = importlib.util.module_from_spec(spec)
spec.loader.exec_module(checker)


class EvidenceTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name) / "fixture"
        shutil.copytree(ROOT / "tests" / "fixtures", self.base)
        self.path = self.base / "manifest.json"
        self.data = json.loads(self.path.read_text())

    def save(self):
        self.path.write_text(json.dumps(self.data))

    def file_record(self, name):
        return {"path": name, "sha256": hashlib.sha256((self.base / name).read_bytes()).hexdigest()}

    def test_valid_fixture(self):
        result = checker.check(self.path)
        self.assertEqual("pass", result["status"])
        self.assertTrue(result["unverified"])

    def test_duplicate_json_keys(self):
        self.path.write_text('{"format_version":1,"format_version":1}')
        with self.assertRaises(checker.InvalidEvidence):
            checker.check(self.path)

    def test_symlinked_snapshot_root_is_unavailable(self):
        link = Path(self.temp.name) / "link"
        link.symlink_to(self.base, target_is_directory=True)
        with self.assertRaises(checker.UnavailableEvidence):
            checker.check(link / "manifest.json")

    def test_cli_outcomes_are_structured(self):
        good = subprocess.run([sys.executable, "-I", str(SCRIPT), str(self.path)], capture_output=True, text=True)
        self.assertEqual(0, good.returncode, good.stderr)
        self.assertEqual("pass", json.loads(good.stdout)["status"])
        self.path.write_text('{"format_version":1,"format_version":1}')
        bad = subprocess.run([sys.executable, "-I", str(SCRIPT), str(self.path)], capture_output=True, text=True)
        self.assertEqual(1, bad.returncode, bad.stderr)
        self.assertEqual("fail", json.loads(bad.stdout)["status"])
        self.data["format_version"] = 999
        self.save()
        unavailable = subprocess.run([sys.executable, "-I", str(SCRIPT), str(self.path)], capture_output=True, text=True)
        self.assertEqual(2, unavailable.returncode, unavailable.stderr)
        self.assertEqual("unavailable", json.loads(unavailable.stdout)["status"])

    def change_run(self, index, mutate):
        name = self.data["runs"][index]["path"]
        value = json.loads((self.base / name).read_text())
        mutate(value)
        (self.base / name).write_text(json.dumps(value))
        self.data["runs"][index] = self.file_record(name)
        self.save()

    def test_catchup_cannot_consume_edge_twice(self):
        self.change_run(1, lambda r: r["steps"][1]["consumed_edges"].append("jump-1"))
        with self.assertRaisesRegex(checker.InvalidEvidence, "more than once"):
            checker.check(self.path)

    def test_two_matching_wrong_runs_still_fail_expected_state(self):
        for i in (0, 1):
            self.change_run(i, lambda r: r["steps"][-1]["state"].update(ammo=99))
        with self.assertRaisesRegex(checker.InvalidEvidence, "accepted expectation"):
            checker.check(self.path)

    def test_intermediate_cadence_drift_is_detected(self):
        self.change_run(1, lambda r: r["steps"][1]["state"].update(x=1.5))
        with self.assertRaisesRegex(checker.InvalidEvidence, "states differ"):
            checker.check(self.path)

    def test_repeated_durable_reward_is_rejected(self):
        self.change_run(1, lambda r: r["steps"][1]["durable_rewards"].append("first-finish"))
        with self.assertRaisesRegex(checker.InvalidEvidence, "Durable reward applied"):
            checker.check(self.path)

    def test_input_identity_is_bound(self):
        self.change_run(1, lambda r: r.update(input_sha256="0" * 64))
        with self.assertRaisesRegex(checker.InvalidEvidence, "another input"):
            checker.check(self.path)

    def test_lost_input_is_rejected(self):
        self.change_run(1, lambda r: r["steps"][0].update(consumed_edges=[]))
        with self.assertRaisesRegex(checker.InvalidEvidence, "edges were lost"):
            checker.check(self.path)

    def test_boolean_is_not_equal_to_numeric_state(self):
        self.change_run(1, lambda r: r["steps"][-1]["state"].update(alive=1))
        with self.assertRaisesRegex(checker.InvalidEvidence, "accepted expectation"):
            checker.check(self.path)

    def test_invalid_rate_and_nonfinite_state_are_rejected(self):
        self.data["contract"]["simulation_hz"] = True
        self.save()
        with self.assertRaises(checker.InvalidEvidence):
            checker.check(self.path)
        self.data["contract"]["simulation_hz"] = 60
        self.change_run(1, lambda r: r["steps"][1]["state"].update(x=float("inf")))
        with self.assertRaises(checker.InvalidEvidence):
            checker.check(self.path)

    def test_missing_run_is_unavailable(self):
        (self.base / "jitter.json").unlink()
        with self.assertRaises(checker.UnavailableEvidence):
            checker.check(self.path)


    def test_malformed_path_and_large_integer_keep_structured_cli_outcome(self):
        self.data["inputs"]["path"] = "invalid\x00.json"
        self.save()
        for malformed in (self.path.read_text(), '{"format_version":1,"x":' + "9" * 5000 + "}"):
            with self.subTest(kind="nul path" if "invalid" in malformed else "large integer"):
                self.path.write_text(malformed)
                result = subprocess.run([sys.executable, "-B", "-I", str(SCRIPT), str(self.path)], capture_output=True, text=True)
                self.assertEqual(1, result.returncode, result.stderr)
                self.assertEqual("fail", json.loads(result.stdout)["status"])
                self.assertNotIn("Traceback", result.stderr)


if __name__ == "__main__":
    unittest.main()
