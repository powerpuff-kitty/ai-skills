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
SCRIPT = ROOT / "scripts" / "check_rgba_tiles.py"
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

    def test_rehashed_wrong_alpha_is_rejected(self):
        raw = bytearray((self.base / "right.rgba").read_bytes())
        raw[3] = 255
        (self.base / "right.rgba").write_bytes(raw)
        self.data["tiles"][1].update(self.file_record("right.rgba"))
        self.save()
        with self.assertRaisesRegex(checker.InvalidEvidence, "pixels differ"):
            checker.check(self.path)

    def test_tile_hole_is_rejected(self):
        self.data["tiles"].pop()
        self.save()
        with self.assertRaisesRegex(checker.InvalidEvidence, "holes"):
            checker.check(self.path)

    def test_tile_overlap_is_rejected(self):
        self.data["tiles"][1]["x"] = 1
        self.save()
        with self.assertRaisesRegex(checker.InvalidEvidence, "Overlapping"):
            checker.check(self.path)

    def test_renderer_rebinding_is_rejected(self):
        self.data["tiles"][0]["renderer_id"] = "new-renderer"
        self.save()
        with self.assertRaisesRegex(checker.InvalidEvidence, "Renderer identity"):
            checker.check(self.path)

    def test_changed_recipe_is_rejected_even_with_new_hash(self):
        (self.base / "recipe.json").write_text('{"seed":24}')
        self.data["recipe"].update(self.file_record("recipe.json"))
        self.save()
        with self.assertRaisesRegex(checker.InvalidEvidence, "Recipe identity"):
            checker.check(self.path)

    def test_pixel_dimensions_cannot_be_metadata_only(self):
        self.data["contract"]["width"] = 8
        self.data["reference"]["width"] = 8
        self.save()
        with self.assertRaisesRegex(checker.InvalidEvidence, "actual dimensions"):
            checker.check(self.path)

    def test_boolean_and_nonfinite_dimensions_are_rejected(self):
        for value in (True, float("nan"), 2**1000):
            with self.subTest(value=str(value)):
                self.data["contract"]["width"] = value
                self.save()
                with self.assertRaises(checker.InvalidEvidence):
                    checker.check(self.path)

    def test_missing_rgba_is_unavailable(self):
        (self.base / "reference.rgba").unlink()
        with self.assertRaises(checker.UnavailableEvidence):
            checker.check(self.path)


    def test_malformed_path_and_large_integer_keep_structured_cli_outcome(self):
        self.data["recipe"]["path"] = "invalid\x00.json"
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
