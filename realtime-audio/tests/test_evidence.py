import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import shutil
import subprocess
import struct
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "check_pcm_timeline.py"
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

    def test_gap_is_preserved_in_capture_time(self):
        result = checker.check(self.path)
        self.assertEqual(16, result["delivered_frames"])
        self.assertEqual(4, result["gap_frames"])
        self.assertEqual(3, result["max_recorded_arrival_latency_ms"])

    def test_undeclared_gap_is_rejected(self):
        self.data["blocks"].pop(1)
        self.save()
        with self.assertRaisesRegex(checker.InvalidEvidence, "Undeclared gap"):
            checker.check(self.path)

    def test_collapsing_a_gap_changes_acquisition_span(self):
        self.data["blocks"].pop(1)
        self.data["blocks"][1]["start_frame"] = 8
        self.save()
        with self.assertRaisesRegex(checker.InvalidEvidence, "frame span"):
            checker.check(self.path)

    def test_cross_clock_latency_is_unavailable(self):
        self.data["blocks"][0]["clock_id"] = "wall-clock"
        self.save()
        with self.assertRaises(checker.UnavailableEvidence):
            checker.check(self.path)

    def test_arrival_before_capture_completion_is_rejected(self):
        self.data["blocks"][0]["arrival_ms"] = 100
        self.save()
        with self.assertRaisesRegex(checker.InvalidEvidence, "precedes capture"):
            checker.check(self.path)

    def test_latency_budget_is_checked(self):
        self.data["blocks"][2]["arrival_ms"] = 200
        self.save()
        with self.assertRaisesRegex(checker.InvalidEvidence, "latency exceeds"):
            checker.check(self.path)

    def test_old_session_output_is_rejected(self):
        self.data["blocks"][0]["session_id"] = "previous-session"
        self.save()
        with self.assertRaisesRegex(checker.InvalidEvidence, "another session"):
            checker.check(self.path)

    def test_truncated_wav_is_rejected_even_when_rehashed(self):
        raw = (self.base / "capture.wav").read_bytes()
        (self.base / "capture.wav").write_bytes(raw[:-2])
        self.data["wav"] = self.file_record("capture.wav")
        self.save()
        with self.assertRaisesRegex(checker.InvalidEvidence, "truncated"):
            checker.check(self.path)

    def test_boolean_frames_and_nonfinite_time_are_rejected(self):
        original = copy.deepcopy(self.data)
        for value in (True, float("nan"), 2**1000):
            self.data = copy.deepcopy(original)
            self.data["blocks"][0]["arrival_ms"] = value
            self.save()
            with self.subTest(value=str(value)), self.assertRaises(checker.InvalidEvidence):
                checker.check(self.path)
        self.data = original
        self.data["blocks"][0]["frames"] = True
        self.save()
        with self.assertRaises(checker.InvalidEvidence):
            checker.check(self.path)

    def test_missing_wav_is_unavailable(self):
        (self.base / "capture.wav").unlink()
        with self.assertRaises(checker.UnavailableEvidence):
            checker.check(self.path)


    def test_malformed_path_and_large_integer_keep_structured_cli_outcome(self):
        self.data["wav"]["path"] = "invalid\x00.json"
        self.save()
        for malformed in (self.path.read_text(), '{"format_version":1,"x":' + "9" * 5000 + "}"):
            with self.subTest(kind="nul path" if "invalid" in malformed else "large integer"):
                self.path.write_text(malformed)
                result = subprocess.run([sys.executable, "-B", "-I", str(SCRIPT), str(self.path)], capture_output=True, text=True)
                self.assertEqual(1, result.returncode, result.stderr)
                self.assertEqual("fail", json.loads(result.stdout)["status"])
                self.assertNotIn("Traceback", result.stderr)


    def replace_wav(self, raw):
        (self.base / "capture.wav").write_bytes(raw)
        self.data["wav"] = self.file_record("capture.wav")
        self.save()

    def test_rehashed_partial_stereo_frame_cannot_be_dropped(self):
        raw = bytearray((self.base / "capture.wav").read_bytes() + b"\x11\x22")
        struct.pack_into("<I", raw, 4, len(raw) - 8)
        struct.pack_into("<I", raw, 40, len(raw) - 44)
        self.replace_wav(raw)
        with self.assertRaisesRegex(checker.InvalidEvidence, "partial frame"):
            checker.check(self.path)

    def test_declared_precision_must_be_pcm16(self):
        raw = bytearray((self.base / "capture.wav").read_bytes())
        struct.pack_into("<H", raw, 34, 12)
        self.replace_wav(raw)
        result = subprocess.run([sys.executable, "-B", "-I", str(SCRIPT), str(self.path)], capture_output=True, text=True)
        self.assertEqual(2, result.returncode, result.stderr)
        self.assertEqual("unavailable", json.loads(result.stdout)["status"])

    def test_oversized_chunk_keeps_structured_failure(self):
        raw = bytearray((self.base / "capture.wav").read_bytes())
        struct.pack_into("<I", raw, 16, 0xFFFFFFFF)
        self.replace_wav(raw)
        result = subprocess.run([sys.executable, "-B", "-I", str(SCRIPT), str(self.path)], capture_output=True, text=True)
        self.assertEqual(1, result.returncode, result.stderr)
        self.assertEqual("fail", json.loads(result.stdout)["status"])
        self.assertNotIn("Traceback", result.stderr)

    def test_format_alignment_and_byte_rate_are_checked(self):
        original = (self.base / "capture.wav").read_bytes()
        for offset, packing, value in ((32, "<H", 2), (28, "<I", 8000)):
            with self.subTest(offset=offset):
                raw = bytearray(original)
                struct.pack_into(packing, raw, offset, value)
                self.replace_wav(raw)
                with self.assertRaisesRegex(checker.InvalidEvidence, "alignment or byte rate"):
                    checker.check(self.path)

    def test_empty_audio_is_not_a_measured_zero_signal(self):
        raw = bytearray((self.base / "capture.wav").read_bytes()[:44])
        struct.pack_into("<I", raw, 4, 36)
        struct.pack_into("<I", raw, 40, 0)
        self.replace_wav(raw)
        with self.assertRaises(checker.UnavailableEvidence):
            checker.check(self.path)


if __name__ == "__main__":
    unittest.main()
