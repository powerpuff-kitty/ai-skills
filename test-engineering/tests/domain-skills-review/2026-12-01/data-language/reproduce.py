#!/usr/bin/env python3
"""Bounded review cases against the immutable snapshot; writes only beside this file."""
import copy
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / "source"
CASES = HERE / "repro-cases"
CASES.mkdir(exist_ok=True)


def load(relative):
    return json.loads((SOURCE / relative).read_text(encoding="utf-8"))


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return path


def run(name, package, script, paths):
    command = [sys.executable, "-I", "-B", str(SOURCE / package / "scripts" / script)]
    command += [str(path) for path in paths]
    result = subprocess.run(command, capture_output=True, text=True, timeout=10)
    value = {"name": name, "command": command, "exit_code": result.returncode,
             "stdout": result.stdout, "stderr": result.stderr}
    results.append(value)
    return value


results = []

# An otherwise valid flat catalogue with an unsupported JSON type for method.
catalogue = load("localization-engineering/tests/fixtures/catalogue.json")
catalogue["messages"][0]["targets"][0]["method"] = []
run("localization-method-array", "localization-engineering", "check_catalogue.py",
    [write_json(CASES / "localization-method-array.json", catalogue)])

# Retain a complete real fixture bundle; change only kind and its file hash.
bundle = CASES / "translation-kind-array"
shutil.copytree(SOURCE / "document-translation/tests/fixtures/station-note", bundle,
                dirs_exist_ok=True)
extraction = json.loads((bundle / "extraction.json").read_text(encoding="utf-8"))
extraction["segments"][0]["kind"] = []
extraction_path = write_json(bundle / "extraction.json", extraction)
manifest = json.loads((bundle / "manifest.json").read_text(encoding="utf-8"))
manifest["extraction"]["sha256"] = hashlib.sha256(extraction_path.read_bytes()).hexdigest()
manifest["extraction_review"]["extraction_sha256"] = manifest["extraction"]["sha256"]
translation = json.loads((bundle / "fr.json").read_text(encoding="utf-8"))
for segment in translation["segments"]:
    if segment["review"]["status"] == "reviewed":
        segment["review"]["extraction_sha256"] = manifest["extraction"]["sha256"]
translation_path = write_json(bundle / "fr.json", translation)
manifest["translation"]["sha256"] = hashlib.sha256(translation_path.read_bytes()).hexdigest()
run("translation-kind-array", "document-translation", "check_alignment.py",
    [write_json(bundle / "manifest.json", manifest)])

# Invalid outcome type in an otherwise valid captured run.
baseline = load("model-evaluation/tests/fixtures/baseline.json")
baseline["observations"][0]["status"] = []
run("model-observed-status-array", "model-evaluation", "evaluate_results.py",
    [SOURCE / "model-evaluation/tests/fixtures/suite.json",
     write_json(CASES / "model-observed-status-array.json", baseline)])

# Deep JSON is small and within every helper's documented byte bound.
deep_path = CASES / "deep-json.json"
deep_path.write_text('{"format_version":1,"unused":' + "[" * 1100 + "0" + "]" * 1100 + "}",
                     encoding="utf-8")
for package, script, extra in [
    ("localization-engineering", "check_catalogue.py", []),
    ("document-translation", "check_alignment.py", []),
    ("model-evaluation", "evaluate_results.py",
     [SOURCE / "model-evaluation/tests/fixtures/baseline.json"]),
]:
    run(package + "-deep-json", package, script, [deep_path, *extra])

# JSON integers are exact before this helper explicitly converts them to float.
controls = load("geospatial-processing/tests/fixtures/route-controls.json")
candidate = load("geospatial-processing/tests/fixtures/route-candidate.json")
controls["axis_tolerances"] = [0.5, 0]
controls["points"] = [{"id": "p", "expected": [9007199254740992, 0]}]
candidate["points"] = [{"id": "p", "coordinates": [9007199254740993, 0]}]
run("spatial-large-integer-residual", "geospatial-processing", "check_controls.py",
    [write_json(CASES / "spatial-controls.json", controls),
     write_json(CASES / "spatial-candidate.json", candidate)])

# Ensure every package-local Markdown reference remains inside and exists.
local_links = []
for package in ["source-ingestion", "geospatial-processing", "localization-engineering",
                "document-translation", "model-evaluation"]:
    package_root = SOURCE / package
    checked, errors = 0, []
    for path in package_root.rglob("*.md"):
        if path.name.startswith("observations-"):
            continue
        for target in re.findall(r"\]\(([^)]+)\)", path.read_text(encoding="utf-8")):
            if "://" in target or target.startswith("#"):
                continue
            checked += 1
            destination = (path.parent / target.split("#", 1)[0]).resolve()
            if not destination.is_relative_to(package_root.resolve()) or not destination.exists():
                errors.append({"file": str(path.relative_to(SOURCE)), "target": target})
    local_links.append({"package": package, "local_links_checked": checked, "errors": errors})

report = {"snapshot": "b25015d82af98ccb1d11dc4da6821f9cac004f7f", "python": sys.version,
          "cases": results, "local_links": local_links}
write_json(HERE / "repro-results.json", report)
print(json.dumps({"cases": [{"name": x["name"], "exit_code": x["exit_code"],
                            "stdout": x["stdout"], "stderr_last_line": x["stderr"].splitlines()[-1:]}
                           for x in results], "local_links": local_links}, indent=2))
