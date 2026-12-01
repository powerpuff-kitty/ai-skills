import copy
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("localization_catalogue", ROOT / "scripts/check_catalogue.py")
CHECK = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(CHECK)
FIXTURE = ROOT / "tests/fixtures/catalogue.json"


class CatalogueChecks(unittest.TestCase):
    def setUp(self):
        self.data = json.loads(FIXTURE.read_text(encoding="utf-8"))

    def fails_with(self, fragment):
        result = CHECK.check(self.data)
        self.assertEqual(result["status"], "fail")
        self.assertTrue(any(fragment in error for error in result["errors"]), result)

    def test_complete_records_keep_drafts_distinct(self):
        result = CHECK.check(self.data)
        self.assertEqual(result["status"], "pass")
        self.assertEqual(result["recorded_reviews"], 1)
        self.assertEqual(result["drafts"], 3)
        self.assertIn("linguistic quality", result["unverified"])

    def test_changed_context_invalidates_translation(self):
        self.data["messages"][0]["context"] = "Destructive removal confirmation"
        self.fails_with("stale translation source")

    def test_missing_parameter_is_rejected(self):
        self.data["messages"][0]["targets"][0]["text"] = "Trajets pour R-17"
        self.fails_with("interpolation parameters differ")

    def test_protected_identifier_is_not_translated(self):
        self.data["messages"][0]["targets"][1]["text"] = "{{count}} مسارات للخط R-18"
        self.fails_with("protected token missing")

    def test_target_change_invalidates_review(self):
        self.data["messages"][0]["targets"][0]["text"] += " disponibles"
        self.fails_with("stale review target")

    def test_rebound_source_does_not_refresh_old_review(self):
        entry = self.data["messages"][0]
        entry["context"] = "New context requiring review"
        source_hash = CHECK.digest([entry["id"], entry["context"], entry["source"]])
        entry["source_sha256"] = source_hash
        for target in entry["targets"]:
            target["source_sha256"] = source_hash
        self.fails_with("stale review source/context")

    def test_duplicate_message_id_is_not_overwritten(self):
        self.data["messages"].append(copy.deepcopy(self.data["messages"][0]))
        self.fails_with("duplicate message")

    def test_duplicate_locale_is_not_coverage(self):
        targets = self.data["messages"][0]["targets"]
        targets.append(copy.deepcopy(targets[0]))
        self.fails_with("duplicate target locale")

    def test_missing_target_is_explicit(self):
        self.data["messages"][0]["targets"].pop()
        self.fails_with("target locale coverage")

    def test_unsupported_icu_syntax_is_unavailable(self):
        self.data["messages"][1]["source"] = "{count, plural, one {item} other {items}}"
        with self.assertRaises(CHECK.InputError):
            CHECK.check(self.data)

    def test_boolean_version_is_invalid(self):
        self.data["format_version"] = True
        with self.assertRaises(CHECK.InputError):
            CHECK.check(self.data)

    def test_cli_malformed_translation_method_is_unavailable(self):
        script = ROOT / "scripts/check_catalogue.py"
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "catalogue.json"
            for value in ([], {}, True, None, 7, "unsupported"):
                with self.subTest(value=value):
                    self.data["messages"][0]["targets"][0]["method"] = value
                    with self.assertRaises(CHECK.InputError):
                        CHECK.check(self.data)
                    path.write_text(json.dumps(self.data), encoding="utf-8")
                    result = subprocess.run([sys.executable, "-I", str(script), str(path)], capture_output=True, text=True)
                    self.assertEqual(result.returncode, 2, result.stderr)
                    output = json.loads(result.stdout)
                    self.assertEqual(output["status"], "unavailable")
                    self.assertIn("method", output["reason"])
                    self.assertNotIn("Traceback", result.stderr)

    def test_cli_excessive_json_nesting_is_unavailable(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "nested.json"
            path.write_text('{"format_version":1,"unused":' + "[" * 10000 + "0" + "]" * 10000 + "}", encoding="utf-8")
            result = subprocess.run([sys.executable, "-I", str(ROOT / "scripts/check_catalogue.py"), str(path)], capture_output=True, text=True)
            self.assertEqual(result.returncode, 2, result.stderr)
            output = json.loads(result.stdout)
            self.assertEqual(output["status"], "unavailable")
            self.assertIn("nesting", output["reason"])
            self.assertNotIn("Traceback", result.stderr)

    def test_cli_statuses_and_duplicate_json_key(self):
        script = ROOT / "scripts/check_catalogue.py"
        valid = subprocess.run([sys.executable, "-I", str(script), str(FIXTURE)], capture_output=True, text=True)
        self.assertEqual(valid.returncode, 0, valid.stderr)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "catalogue.json"
            self.data["messages"][0]["targets"].pop()
            path.write_text(json.dumps(self.data), encoding="utf-8")
            conflict = subprocess.run([sys.executable, "-I", str(script), str(path)], capture_output=True, text=True)
            self.assertEqual(conflict.returncode, 1)
            path.write_text('{"format_version":1,"format_version":1}', encoding="utf-8")
            unavailable = subprocess.run([sys.executable, "-I", str(script), str(path)], capture_output=True, text=True)
            self.assertEqual(unavailable.returncode, 2)
            self.assertEqual(json.loads(unavailable.stdout)["status"], "unavailable")
            self.assertNotIn("Traceback", unavailable.stderr)


if __name__ == "__main__":
    unittest.main()
