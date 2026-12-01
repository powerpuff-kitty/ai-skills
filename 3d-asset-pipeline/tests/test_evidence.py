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
SCRIPT = ROOT / "scripts" / "check_asset_records.py"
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

    def change_inspection(self, which, mutate):
        name = which + "-inspection.json"
        value = json.loads((self.base / name).read_text())
        mutate(value)
        (self.base / name).write_text(json.dumps(value))
        self.data[which]["inspection"] = self.file_record(name)
        self.save()

    def test_image_permission_does_not_allow_geometry(self):
        self.change_inspection("source", lambda r: r["declared_rights"].update(geometry=False))
        with self.assertRaisesRegex(checker.InvalidEvidence, "not declared allowed"):
            checker.check(self.path)

    def test_unknown_rights_are_unavailable(self):
        self.change_inspection("source", lambda r: r["declared_rights"].update(geometry="unknown"))
        with self.assertRaises(checker.UnavailableEvidence):
            checker.check(self.path)

    def test_asset_hash_is_bound(self):
        (self.base / "candidate.obj").write_text("changed geometry")
        with self.assertRaisesRegex(checker.InvalidEvidence, "recorded hash"):
            checker.check(self.path)

    def test_inspection_cannot_be_reused_for_another_asset(self):
        self.change_inspection("candidate", lambda r: r.update(artifact_sha256="0" * 64))
        with self.assertRaisesRegex(checker.InvalidEvidence, "another asset"):
            checker.check(self.path)

    def test_material_loss_is_rejected(self):
        self.change_inspection("candidate", lambda r: r.update(materials_sha256="1" * 64))
        with self.assertRaisesRegex(checker.InvalidEvidence, "materials_sha256 changed"):
            checker.check(self.path)

    def test_semantic_identity_is_preserved(self):
        self.change_inspection("candidate", lambda r: r.update(semantic_ids=[]))
        with self.assertRaisesRegex(checker.InvalidEvidence, "semantic_ids changed"):
            checker.check(self.path)

    def test_axis_or_scale_error_is_rejected(self):
        self.change_inspection("candidate", lambda r: r["world_controls"][1].update(position_m=[0, 0, 100]))
        with self.assertRaisesRegex(checker.InvalidEvidence, "control exceeds"):
            checker.check(self.path)

    def test_decoded_texture_budget_is_checked(self):
        self.change_inspection("candidate", lambda r: r.update(decoded_texture_bytes=1025))
        with self.assertRaisesRegex(checker.InvalidEvidence, "decoded budget"):
            checker.check(self.path)

    def test_boolean_counts_and_nonfinite_controls_are_rejected(self):
        original = (self.base / "candidate-inspection.json").read_text()
        for field in ("boolean", "nonfinite"):
            (self.base / "candidate-inspection.json").write_text(original)
            if field == "boolean":
                self.change_inspection("candidate", lambda r: r.update(vertex_count=True))
            else:
                self.change_inspection("candidate", lambda r: r["world_controls"][0].update(position_m=[float("inf"), 0, 0]))
            with self.subTest(field=field), self.assertRaises(checker.InvalidEvidence):
                checker.check(self.path)

    def test_missing_inspection_is_unavailable(self):
        (self.base / "source-inspection.json").unlink()
        with self.assertRaises(checker.UnavailableEvidence):
            checker.check(self.path)


    def test_malformed_path_and_large_integer_keep_structured_cli_outcome(self):
        self.data["source"]["artifact"]["path"] = "invalid\x00.json"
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
