import copy
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("controls", ROOT / "scripts/check_controls.py")
HELPER = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(HELPER)


def fixture(stem="terrain"):
    controls, _ = HELPER.read_json(ROOT / "tests/fixtures" / (stem + "-controls.json"))
    candidate, _ = HELPER.read_json(ROOT / "tests/fixtures" / (stem + "-candidate.json"))
    return controls, candidate


class ControlTests(unittest.TestCase):
    def test_large_integer_coordinates_cannot_round_into_a_pass(self):
        controls, candidate = fixture("route")
        controls["points"][0]["expected"][0] = 9007199254740992
        candidate["points"][0]["coordinates"][0] = 9007199254740993
        with self.assertRaisesRegex(ValueError, "exact floating-point"):
            HELPER.assess(controls, candidate)

    def test_terrain_and_route_controls_pass(self):
        for stem in ("terrain", "route"):
            with self.subTest(stem=stem):
                self.assertEqual(HELPER.assess(*fixture(stem))[1], 0)

    def test_matching_labels_do_not_hide_swapped_axes(self):
        controls, candidate = fixture("route")
        for point in candidate["points"]:
            point["coordinates"].reverse()
        report, code = HELPER.assess(controls, candidate)
        self.assertEqual(code, 1)
        self.assertTrue(any("tolerance" in x for x in report["failures"]))

    def test_wrong_vertical_offset_is_rejected(self):
        controls, candidate = fixture()
        candidate["points"][0]["coordinates"][2] += 30
        self.assertEqual(HELPER.assess(controls, candidate)[1], 1)

    def test_missing_values_are_not_measured_zero(self):
        controls, candidate = fixture()
        candidate["points"][2]["coordinates"] = [0, 0, 0]
        self.assertEqual(HELPER.assess(controls, candidate)[1], 1)
        controls, candidate = fixture()
        candidate["points"][0]["coordinates"] = None
        self.assertEqual(HELPER.assess(controls, candidate)[1], 1)

    def test_metadata_mismatch_is_a_conflict(self):
        for field, value in (("frame", "other-local-frame"), ("units", ["m", "m", "ft"]),
                             ("vertical_reference", "unrelated-height-datum")):
            controls, candidate = fixture()
            candidate[field] = value
            self.assertEqual(HELPER.assess(controls, candidate)[1], 1)

    def test_unknown_vertical_datum_cannot_pass_height_validation(self):
        controls, candidate = fixture()
        controls["vertical_reference"] = candidate["vertical_reference"] = "unknown"
        with self.assertRaisesRegex(ValueError, "unresolved"):
            HELPER.assess(controls, candidate)

    def test_fitting_controls_are_not_withheld_checks(self):
        controls, candidate = fixture()
        controls["fit_ids"].append("p-1")
        self.assertEqual(HELPER.assess(controls, candidate)[1], 1)

    def test_missing_and_duplicate_control_ids(self):
        controls, candidate = fixture()
        candidate["points"].pop(0)
        self.assertEqual(HELPER.assess(controls, candidate)[1], 1)
        controls, candidate = fixture()
        candidate["points"].append(copy.deepcopy(candidate["points"][0]))
        with self.assertRaisesRegex(ValueError, "duplicate"):
            HELPER.assess(controls, candidate)

    def test_numbers_are_finite_and_not_boolean(self):
        for value in (True, float("nan"), float("inf"), 10 ** 400):
            controls, candidate = fixture()
            candidate["points"][0]["coordinates"][0] = value
            with self.subTest(value=str(value)[:20]), self.assertRaises(ValueError):
                HELPER.assess(controls, candidate)

    def test_tolerance_is_checked_before_scoring(self):
        for value in (True, -1, float("nan")):
            controls, candidate = fixture()
            controls["axis_tolerances"][0] = value
            with self.assertRaises(ValueError):
                HELPER.assess(controls, candidate)

    def test_empty_or_nodata_only_is_unavailable(self):
        controls, candidate = fixture()
        controls["points"] = []
        with self.assertRaises(ValueError):
            HELPER.assess(controls, candidate)
        controls, candidate = fixture()
        controls["points"] = [controls["points"][-1]]
        with self.assertRaisesRegex(ValueError, "nodata-only"):
            HELPER.assess(controls, candidate)

    def test_residual_overflow_is_a_conflict_with_finite_json(self):
        controls, candidate = fixture("route")
        controls["points"][0]["expected"][0] = -1e308
        candidate["points"][0]["coordinates"][0] = 1e308
        report, code = HELPER.assess(controls, candidate)
        self.assertEqual(code, 1)
        json.dumps(report, allow_nan=False)

    def test_cli_status_and_bad_input(self):
        controls_path = ROOT / "tests/fixtures/terrain-controls.json"
        good_path = ROOT / "tests/fixtures/terrain-candidate.json"
        def run(path):
            done = subprocess.run([sys.executable, "-I", str(ROOT / "scripts/check_controls.py"), str(controls_path), str(path)], text=True, capture_output=True)
            return done.returncode, json.loads(done.stdout)["status"]
        self.assertEqual(run(good_path), (0, "pass"))
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "candidate.json"
            _, candidate = fixture()
            candidate["points"][0]["coordinates"][2] += 30
            path.write_text(json.dumps(candidate))
            self.assertEqual(run(path), (1, "conflict"))
            for payload in ('{"format_version":true}', '{"x": NaN}', '{"x":1,"x":2}', '{'):
                path.write_text(payload)
                self.assertEqual(run(path), (2, "unavailable"))
            self.assertEqual(run(Path(tmp) / "missing.json"), (2, "unavailable"))


if __name__ == "__main__":
    unittest.main()
