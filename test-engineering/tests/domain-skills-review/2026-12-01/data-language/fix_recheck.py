#!/usr/bin/env python3
"""Recheck only the reviewed corrections; never write into either source copy."""
import concurrent.futures
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
BASE = HERE.parent
ORIGINAL = BASE / "source"
FIXED = BASE / "fixed-data-language"
MANIFEST = FIXED / "source-sha256.json"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def identity_check():
    manifest = json.loads(MANIFEST.read_text())
    actual = {name: sha(FIXED / name) for name in manifest}
    extra = sorted(str(path.relative_to(FIXED)) for path in FIXED.rglob("*")
                   if path.is_file() and path != MANIFEST and str(path.relative_to(FIXED)) not in manifest)
    return {"manifest_sha256": sha(MANIFEST), "files_checked": len(manifest),
            "mismatches": [name for name in manifest if manifest[name] != actual[name]],
            "unlisted_files": extra, "hashes": actual}


def command_result(name, command, cwd=None):
    result = subprocess.run(command, cwd=cwd, capture_output=True, text=True, timeout=30)
    return {"name": name, "command": command, "cwd": str(cwd) if cwd else None,
            "exit_code": result.returncode, "stdout": result.stdout, "stderr": result.stderr}


before = identity_check()
original_results = json.loads((HERE / "repro-results.json").read_text())
original_jobs = []
for case in original_results["cases"]:
    command = [str(FIXED / Path(arg).relative_to(ORIGINAL))
               if arg.startswith(str(ORIGINAL) + "/") else arg for arg in case["command"]]
    original_jobs.append((case["name"], command))

focused = [
    ("localization-engineering", "test_catalogue.py", [
        "CatalogueChecks.test_cli_malformed_translation_method_is_unavailable",
        "CatalogueChecks.test_cli_excessive_json_nesting_is_unavailable",
        "CatalogueChecks.test_complete_records_keep_drafts_distinct",
        "CatalogueChecks.test_cli_statuses_and_duplicate_json_key",
    ]),
    ("document-translation", "test_alignment.py", [
        "AlignmentChecks.test_cli_malformed_segment_kind_is_unavailable",
        "AlignmentChecks.test_cli_excessive_nested_artifact_is_unavailable",
        "AlignmentChecks.test_independent_languages_and_drafts",
    ]),
    ("model-evaluation", "test_evaluation.py", [
        "CaptureEvaluation.test_cli_malformed_case_kind_is_unavailable",
        "CaptureEvaluation.test_cli_malformed_expected_status_is_unavailable",
        "CaptureEvaluation.test_cli_malformed_observed_status_is_unavailable",
        "CaptureEvaluation.test_cli_excessive_json_nesting_is_unavailable",
        "CaptureEvaluation.test_accepted_fixture_keeps_unknown_metrics_unknown",
        "CaptureEvaluation.test_cli_pass_failure_and_bad_evidence",
    ]),
    ("geospatial-processing", "test_controls.py", [
        "ControlTests.test_large_integer_coordinates_cannot_round_into_a_pass",
        "ControlTests.test_terrain_and_route_controls_pass",
        "ControlTests.test_numbers_are_finite_and_not_boolean",
        "ControlTests.test_residual_overflow_is_a_conflict_with_finite_json",
    ]),
]

with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
    originals = list(pool.map(lambda job: command_result(*job), original_jobs))
    focused_results = list(pool.map(
        lambda spec: command_result(spec[0],
            [sys.executable, "-I", "-B", str(FIXED / spec[0] / "tests" / spec[1]), *spec[2], "-v"],
            FIXED / spec[0]), focused))

# Exercise both supported endpoints and just-outside values through the actual CLI.
boundary_results = []
maximum = 2 ** 53 - 1
base_controls = json.loads((FIXED / "geospatial-processing/tests/fixtures/route-controls.json").read_text())
base_candidate = json.loads((FIXED / "geospatial-processing/tests/fixtures/route-candidate.json").read_text())
with tempfile.TemporaryDirectory(prefix="data-language-fix-") as temporary:
    for name, reference, candidate, expected_status in [
        ("positive-maximum-equal", maximum, maximum, "pass"),
        ("negative-maximum-equal", -maximum, -maximum, "pass"),
        ("positive-neighbor-conflict", maximum - 1, maximum, "conflict"),
        ("negative-neighbor-conflict", -maximum, -maximum + 1, "conflict"),
        ("positive-reference-outside", maximum + 1, maximum, "unavailable"),
        ("negative-reference-outside", -maximum - 1, -maximum, "unavailable"),
        ("positive-candidate-outside", maximum, maximum + 1, "unavailable"),
        ("negative-candidate-outside", -maximum, -maximum - 1, "unavailable"),
    ]:
        controls = dict(base_controls, axis_tolerances=[0.5, 0],
                        points=[{"id": "p", "expected": [reference, 0]}])
        observed = dict(base_candidate, points=[{"id": "p", "coordinates": [candidate, 0]}])
        controls_path, candidate_path = Path(temporary) / "controls.json", Path(temporary) / "candidate.json"
        controls_path.write_text(json.dumps(controls))
        candidate_path.write_text(json.dumps(observed))
        result = command_result(name, [sys.executable, "-I", "-B",
            str(FIXED / "geospatial-processing/scripts/check_controls.py"),
            str(controls_path), str(candidate_path)])
        result.update(controls=controls, candidate=observed, expected_status=expected_status)
        boundary_results.append(result)

after = identity_check()
output = {"python": sys.version, "before": before, "after": after,
          "original_repro_results": originals, "focused_tests": focused_results,
          "spatial_boundaries": boundary_results}
(HERE / "fix-recheck-results.json").write_text(json.dumps(output, indent=2) + "\n")
for result in focused_results:
    (HERE / ("fix-" + result["name"] + "-tests.txt")).write_text(result["stdout"] + result["stderr"])

def concise(result):
    return {"name": result["name"], "exit_code": result["exit_code"],
            "result": json.loads(result["stdout"]), "stderr": result["stderr"]}

print(json.dumps({"manifest_sha256": before["manifest_sha256"],
    "all_source_hashes_still_match": not before["mismatches"] and not after["mismatches"] and before == after,
    "original_repros": [concise(result) for result in originals],
    "focused_tests": [{"name": result["name"], "exit_code": result["exit_code"],
                       "tail": result["stderr"].splitlines()[-4:]} for result in focused_results],
    "spatial_boundaries": [{"name": result["name"], "exit_code": result["exit_code"],
                            "expected_status": result["expected_status"],
                            "actual_status": json.loads(result["stdout"])["status"]}
                           for result in boundary_results]}, indent=2))
