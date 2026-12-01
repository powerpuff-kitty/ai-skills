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
SPEC = importlib.util.spec_from_file_location("document_alignment", ROOT / "scripts/check_alignment.py")
CHECK = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(CHECK)
FIXTURE = ROOT / "tests/fixtures/station-note"


class AlignmentChecks(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.base = Path(self.tmp.name) / "case"
        shutil.copytree(FIXTURE, self.base)
        self.manifest_path = self.base / "manifest.json"
        self.manifest = json.loads(self.manifest_path.read_text(encoding="utf-8"))

    def write_json(self, name, data, refresh=True):
        path = self.base / self.manifest[name]["path"]
        path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        if refresh:
            self.manifest[name]["sha256"] = hashlib.sha256(path.read_bytes()).hexdigest()
        self.manifest_path.write_text(json.dumps(self.manifest), encoding="utf-8")

    def read(self, name):
        return json.loads((self.base / self.manifest[name]["path"]).read_text(encoding="utf-8"))

    def fails_with(self, fragment):
        result = CHECK.check(self.manifest_path)
        self.assertEqual(result["status"], "fail")
        self.assertTrue(any(fragment in error for error in result["errors"]), result)

    def test_independent_languages_and_drafts(self):
        for name in ("manifest.json", "manifest-en.json"):
            result = CHECK.check(self.base / name)
            self.assertEqual(result["status"], "pass")
            self.assertEqual(result["segments"], 3)
            self.assertEqual(result["recorded_target_reviews"], 1)
            self.assertEqual(result["drafts"], 2)
            self.assertIn("linguistic quality", result["unverified"])

    def test_changed_original_does_not_match_old_extraction(self):
        (self.base / "source.txt").write_text("Different source bytes", encoding="utf-8")
        self.fails_with("source: file hash differs")

    def test_missing_segment_is_not_a_complete_translation(self):
        value = self.read("translation")
        value["segments"].pop()
        self.write_json("translation", value)
        self.fails_with("coverage differs")

    def test_insertion_does_not_reassign_old_segments(self):
        value = self.read("extraction")
        value["segments"].insert(1, {"id": "inserted", "kind": "paragraph", "text": "Новая строка.", "anchor": {"page": 1}})
        self.write_json("extraction", value)
        self.fails_with("coverage differs")

    def test_duplicate_segment_is_rejected(self):
        value = self.read("translation")
        value["segments"][1]["id"] = value["segments"][0]["id"]
        self.write_json("translation", value)
        self.fails_with("duplicate target segment")

    def test_reordered_translation_is_not_assembled_in_wrong_order(self):
        value = self.read("translation")
        value["segments"].reverse()
        self.write_json("translation", value)
        self.fails_with("reading order differs")

    def test_target_change_invalidates_review_even_with_new_file_hash(self):
        value = self.read("translation")
        value["segments"][0]["text"] = "La station a ouvert en 1985."
        self.write_json("translation", value)
        self.fails_with("stale review binding target_text_sha256")

    def test_glossary_change_invalidates_old_review(self):
        value = self.read("glossary")
        value["entries"].append({"source": "проход", "en": "passage", "fr": "passage"})
        self.write_json("glossary", value)
        self.fails_with("stale review binding glossary_sha256")

    def test_boolean_page_anchor_is_invalid(self):
        value = self.read("extraction")
        value["segments"][0]["anchor"]["page"] = True
        self.write_json("extraction", value)
        with self.assertRaises(CHECK.InputError):
            CHECK.check(self.manifest_path)

    def test_escaping_artifact_path_is_unavailable(self):
        self.manifest["source"]["path"] = "../outside.txt"
        self.manifest_path.write_text(json.dumps(self.manifest), encoding="utf-8")
        with self.assertRaises(CHECK.InputError):
            CHECK.check(self.manifest_path)

    def test_symlink_escape_is_unavailable(self):
        outside = Path(self.tmp.name) / "outside.txt"
        outside.write_text("external", encoding="utf-8")
        (self.base / "external.txt").symlink_to(outside)
        self.manifest["source"]["path"] = "external.txt"
        self.manifest_path.write_text(json.dumps(self.manifest), encoding="utf-8")
        with self.assertRaises(CHECK.InputError):
            CHECK.check(self.manifest_path)

    def test_cli_malformed_segment_kind_is_unavailable(self):
        extraction = self.read("extraction")
        script = ROOT / "scripts/check_alignment.py"
        for value in ([], {}, True, None, 7, "unsupported"):
            with self.subTest(value=value):
                extraction["segments"][0]["kind"] = value
                self.write_json("extraction", extraction)
                with self.assertRaises(CHECK.InputError):
                    CHECK.check(self.manifest_path)
                result = subprocess.run([sys.executable, "-I", str(script), str(self.manifest_path)], text=True, capture_output=True)
                self.assertEqual(result.returncode, 2, result.stderr)
                output = json.loads(result.stdout)
                self.assertEqual(output["status"], "unavailable")
                self.assertIn("kind", output["reason"])
                self.assertNotIn("Traceback", result.stderr)

    def test_cli_excessive_nested_artifact_is_unavailable(self):
        path = self.base / self.manifest["extraction"]["path"]
        path.write_text('{"format_version":1,"unused":' + "[" * 10000 + "0" + "]" * 10000 + "}", encoding="utf-8")
        self.manifest["extraction"]["sha256"] = hashlib.sha256(path.read_bytes()).hexdigest()
        self.manifest_path.write_text(json.dumps(self.manifest), encoding="utf-8")
        result = subprocess.run([sys.executable, "-I", str(ROOT / "scripts/check_alignment.py"), str(self.manifest_path)], text=True, capture_output=True)
        self.assertEqual(result.returncode, 2, result.stderr)
        output = json.loads(result.stdout)
        self.assertEqual(output["status"], "unavailable")
        self.assertIn("nesting", output["reason"])
        self.assertNotIn("Traceback", result.stderr)

    def test_cli_missing_artifact_is_not_a_success(self):
        (self.base / "source.txt").unlink()
        result = subprocess.run([sys.executable, "-I", str(ROOT / "scripts/check_alignment.py"), str(self.manifest_path)], text=True, capture_output=True)
        self.assertEqual(result.returncode, 2)
        self.assertEqual(json.loads(result.stdout)["status"], "unavailable")
        self.assertNotIn("Traceback", result.stderr)


if __name__ == "__main__":
    unittest.main()
