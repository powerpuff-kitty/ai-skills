import copy
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("lineage", ROOT / "scripts/check_lineage.py")
HELPER = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(HELPER)


def fixture(stem="telemetry"):
    source, digest = HELPER.read_json(ROOT / "tests/fixtures" / (stem + "-source.json"))
    result, _ = HELPER.read_json(ROOT / "tests/fixtures" / (stem + "-normalized.json"))
    return source, result, digest


class LineageTests(unittest.TestCase):
    def test_two_distinct_capture_contexts(self):
        for stem in ("telemetry", "bulletin"):
            with self.subTest(stem=stem):
                report, code = HELPER.assess(*fixture(stem))
                self.assertEqual(code, 0)
                self.assertEqual(report["status"], "pass")

    def test_duplicate_page_is_deduplicated_but_revision_retained(self):
        report, code = HELPER.assess(*fixture())
        self.assertEqual((code, report["capture_rows"], report["normalized_rows"]), (0, 3, 2))
        source, result, digest = fixture("bulletin")
        result["records"].pop(1)
        self.assertEqual(HELPER.assess(source, result, digest)[1], 1)

    def test_descriptive_enrichment_cannot_refresh_measurement(self):
        source, result, digest = fixture()
        result["records"][0]["event_time"] = result["records"][0]["enriched_at"]
        report, code = HELPER.assess(source, result, digest)
        self.assertEqual(code, 1)
        self.assertTrue(any("event time" in x for x in report["failures"]))

    def test_unknown_clock_cannot_be_fabricated(self):
        source, result, digest = fixture()
        result["records"][1]["event_time"] = source["captured_at"]
        self.assertEqual(HELPER.assess(source, result, digest)[1], 1)

    def test_missing_clock_is_not_silently_unknown(self):
        source, result, digest = fixture()
        del result["records"][1]["event_time"]
        with self.assertRaises(ValueError):
            HELPER.assess(source, result, digest)

    def test_source_qualification_and_duplicate_writes(self):
        for mode in ("provider", "duplicate"):
            source, result, digest = fixture()
            if mode == "provider":
                result["records"][0]["source_id"] = "another-source"
            else:
                result["records"].append(copy.deepcopy(result["records"][0]))
            self.assertEqual(HELPER.assess(source, result, digest)[1], 1)

    def test_unavailable_cannot_be_reported_as_empty(self):
        source, result, digest = fixture()
        source.update(state="unavailable", observations=[])
        result.update(source_state="empty", records=[])
        self.assertEqual(HELPER.assess(source, result, digest)[1], 1)
        result["source_state"] = "unavailable"
        self.assertEqual(HELPER.assess(source, result, digest)[1], 0)

    def test_capture_binding_and_receipt_time_are_checked(self):
        source, result, digest = fixture()
        self.assertEqual(HELPER.assess(source, result, "0" * 64)[1], 1)
        result["records"][0]["source_captured_at"] = result["processed_at"]
        self.assertEqual(HELPER.assess(source, result, digest)[1], 1)

    def test_same_revision_different_content_is_unavailable(self):
        source, result, digest = fixture()
        source["observations"][-1]["position"] = [0, 0]
        with self.assertRaisesRegex(ValueError, "ambiguous"):
            HELPER.assess(source, result, digest)

    def test_equivalent_offsets_preserve_the_instant(self):
        source, result, digest = fixture()
        result["records"][0]["event_time"] = source["observations"][0]["event_time"].replace("09:00:00Z", "10:00:00+01:00")
        self.assertEqual(HELPER.assess(source, result, digest)[1], 0)

    def test_strict_version_timestamp_and_order(self):
        source, result, digest = fixture()
        result["format_version"] = True
        with self.assertRaises(ValueError):
            HELPER.assess(source, result, digest)
        for bad in (True, "2026-01-10T09:00:00", "2026-01-10T09:00:00+00:99"):
            with self.subTest(value=bad), self.assertRaises(ValueError):
                HELPER.instant(bad, "clock")
        source, result, digest = fixture()
        result["processed_at"] = "2025-01-01T00:00:00Z"
        self.assertEqual(HELPER.assess(source, result, digest)[1], 1)

    def test_cli_pass_conflict_and_unavailable(self):
        source_path = ROOT / "tests/fixtures/telemetry-source.json"
        good_path = ROOT / "tests/fixtures/telemetry-normalized.json"
        def run(path):
            done = subprocess.run([sys.executable, "-I", str(ROOT / "scripts/check_lineage.py"), str(source_path), str(path)], text=True, capture_output=True)
            return done.returncode, json.loads(done.stdout)["status"]
        self.assertEqual(run(good_path), (0, "pass"))
        with tempfile.TemporaryDirectory() as tmp:
            bad = Path(tmp) / "bad.json"
            _, data, _ = fixture()
            data["records"][0]["event_time"] = data["processed_at"]
            bad.write_text(json.dumps(data))
            self.assertEqual(run(bad), (1, "conflict"))
            for payload in ('{"format_version":1,"format_version":1}', '{"x": NaN}', '{"x":1e9999}', '{'):
                bad.write_text(payload)
                self.assertEqual(run(bad), (2, "unavailable"))
            self.assertEqual(run(Path(tmp) / "missing.json"), (2, "unavailable"))


if __name__ == "__main__":
    unittest.main()
