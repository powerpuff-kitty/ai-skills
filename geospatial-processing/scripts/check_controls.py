#!/usr/bin/env python3
"""Compare supplied independent controls with coordinates in one declared frame."""
import argparse
import hashlib
import json
import math
from pathlib import Path

MAX_BYTES = 1_048_576
SCOPE = "Supplied control IDs and per-axis residuals in one declared frame only; no CRS transformation, control independence, full coverage or survey certification."


def strict_pairs(pairs):
    value = {}
    for key, item in pairs:
        if key in value:
            raise ValueError("duplicate JSON key")
        value[key] = item
    return value


def reject_constant(value):
    raise ValueError("non-finite JSON number")


def read_json(path):
    with Path(path).open("rb") as handle:
        raw = handle.read(MAX_BYTES + 1)
    if len(raw) > MAX_BYTES:
        raise ValueError("input exceeds 1 MiB")
    data = json.loads(raw.decode("utf-8"), object_pairs_hook=strict_pairs,
                      parse_constant=reject_constant)
    json.dumps(data, allow_nan=False)
    return data, hashlib.sha256(raw).hexdigest()


def nonempty(value, field):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(field + " must be a non-empty string")
    return value


def array(value, field, maximum=10000):
    if not isinstance(value, list) or len(value) > maximum:
        raise ValueError(field + " must be a bounded array")
    return value


def number(value, field):
    if type(value) not in (int, float):
        raise ValueError(field + " must be numeric, not boolean")
    if type(value) is int and abs(value) > 2**53 - 1:
        raise ValueError(field + " integer is outside the exact floating-point comparison range")
    try:
        value = float(value)
    except OverflowError as error:
        raise ValueError(field + " is outside supported finite range") from error
    if not math.isfinite(value):
        raise ValueError(field + " must be finite")
    return value


def vector(value, dimension, field, nullable=False):
    if value is None and nullable:
        return None
    if len(array(value, field, 3)) != dimension:
        raise ValueError(field + " has wrong coordinate dimension")
    return [number(item, field) for item in value]


def metadata(document):
    if not isinstance(document, dict) or type(document.get("format_version")) is not int or document["format_version"] != 1:
        raise ValueError("format_version must be integer 1")
    frame = nonempty(document.get("frame"), "frame")
    if frame.strip().casefold() in {"unknown", "unverified", "unspecified"}:
        raise ValueError("coordinate frame is unresolved")
    axes = array(document.get("axis_order"), "axis_order", 3)
    if len(axes) not in (2, 3) or any(not isinstance(x, str) or not x.strip() for x in axes) or len(set(axes)) != len(axes):
        raise ValueError("axis_order requires two or three distinct labels")
    units = array(document.get("units"), "units", 3)
    if len(units) != len(axes) or any(not isinstance(x, str) or not x.strip() for x in units):
        raise ValueError("units must name each axis unit")
    vertical = document.get("vertical_reference")
    if len(axes) == 3:
        nonempty(vertical, "vertical_reference")
        if vertical.strip().casefold() in {"unknown", "unverified", "unspecified"}:
            raise ValueError("vertical reference is unresolved")
    elif vertical is not None:
        raise ValueError("2D controls do not establish a vertical reference")
    return frame, axes, units, vertical


def records(document, dimension, field):
    result = {}
    for row in array(document.get("points"), "points"):
        if not isinstance(row, dict):
            raise ValueError("point must be an object")
        key = nonempty(row.get("id"), "point id")
        if key in result:
            raise ValueError("duplicate point id")
        if field not in row:
            raise ValueError("point lacks " + field)
        result[key] = vector(row[field], dimension, field, nullable=True)
    if not result:
        raise ValueError("no controls supplied")
    return result


def assess(controls, candidate):
    expected_meta = metadata(controls)
    actual_meta = metadata(candidate)
    dimension = len(expected_meta[1])
    nonempty(controls.get("control_source"), "control_source")
    tolerances = vector(controls.get("axis_tolerances"), dimension, "axis_tolerances")
    if any(x < 0 for x in tolerances):
        raise ValueError("axis tolerances must be non-negative")
    expected = records(controls, dimension, "expected")
    actual = records(candidate, len(actual_meta[1]), "coordinates")
    if not any(value is not None for value in expected.values()):
        raise ValueError("nodata-only controls cannot establish coordinate accuracy")
    fitted = array(controls.get("fit_ids"), "fit_ids")
    if any(not isinstance(x, str) or not x.strip() for x in fitted) or len(set(fitted)) != len(fitted):
        raise ValueError("fit_ids must contain distinct non-empty identifiers")
    failures = []
    if set(fitted) & set(expected):
        failures.append("declared fitting points overlap withheld control IDs")
    if expected_meta != actual_meta:
        failures.append("coordinate frame, axes, units or vertical reference differ")
    if set(expected) != set(actual):
        failures.append("candidate control IDs differ from the accepted control set")
    rows = []
    for key, reference in expected.items():
        if key not in actual:
            continue
        point = actual[key]
        if reference is None or point is None:
            if reference != point:
                failures.append("nodata or measured-point status changed: " + key)
            rows.append({"id": key, "axis_errors": None, "status": "nodata" if reference is None and point is None else "conflict"})
            continue
        if expected_meta != actual_meta:
            continue
        errors = [abs(a - b) for a, b in zip(point, reference)]
        failed = any(not math.isfinite(error) or error > tolerance for error, tolerance in zip(errors, tolerances))
        if failed:
            failures.append("control exceeds accepted per-axis tolerance: " + key)
        rows.append({"id": key, "axis_errors": [x if math.isfinite(x) else None for x in errors],
                     "status": "conflict" if failed else "pass"})
    return {"status": "conflict" if failures else "pass", "scope": SCOPE,
            "control_source": controls["control_source"], "points": rows,
            "failures": failures}, 1 if failures else 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("controls")
    parser.add_argument("candidate")
    args = parser.parse_args()
    try:
        controls, control_hash = read_json(args.controls)
        candidate, candidate_hash = read_json(args.candidate)
        result, code = assess(controls, candidate)
        result.update(controls_sha256=control_hash, candidate_sha256=candidate_hash)
    except (OSError, ValueError, TypeError, OverflowError, RecursionError) as error:
        result = {"status": "unavailable", "scope": SCOPE, "error": str(error)}
        code = 2
    print(json.dumps(result, sort_keys=True, allow_nan=False))
    return code


if __name__ == "__main__":
    raise SystemExit(main())
