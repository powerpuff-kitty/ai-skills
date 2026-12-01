#!/usr/bin/env python3
"""Read-only, bounded evidence check; see the skill reference for its limits."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import re
import sys

MAX_JSON = 1024 * 1024
MAX_ASSET = 16 * 1024 * 1024


class InvalidEvidence(ValueError):
    pass


class UnavailableEvidence(OSError):
    pass


def require(condition, message):
    if not condition:
        raise InvalidEvidence(message)


def integer(value, label, minimum=0, maximum=2**53 - 1):
    require(type(value) is int and minimum <= value <= maximum,
            label + " must be a bounded integer, not a boolean")
    return value


def number(value, label, minimum=None):
    require(type(value) in (int, float) and abs(value) <= 2**53 - 1 and math.isfinite(value),
            label + " must be finite bounded numeric data, not a boolean")
    require(minimum is None or value >= minimum, label + " is below its minimum")
    return value


def word(value, label):
    require(isinstance(value, str) and bool(value.strip()), label + " must be nonempty text")
    return value


def obj(value, label):
    require(isinstance(value, dict), label + " must be an object")
    return value


def array(value, label, minimum=0, maximum=100000):
    require(isinstance(value, list) and minimum <= len(value) <= maximum,
            label + " must be a bounded array")
    return value


def sha(value, label):
    require(isinstance(value, str) and re.fullmatch(r"[0-9a-f]{64}", value) is not None,
            label + " must be a lowercase SHA-256")
    return value


def no_symlink(path):
    for component in (path, *path.parents):
        if component.is_symlink():
            raise UnavailableEvidence("Symlink inputs are unsupported")


def read_bytes(path, limit):
    no_symlink(path)
    try:
        with path.open("rb") as handle:
            data = handle.read(limit + 1)
    except OSError as exc:
        raise UnavailableEvidence("Required input is unavailable: " + path.name) from exc
    require(len(data) <= limit, "Input exceeds the bounded checker limit")
    return data


def pairs(items):
    result = {}
    for key, value in items:
        require(key not in result, "Duplicate JSON object key")
        result[key] = value
    return result


def reject_constant(value):
    raise InvalidEvidence("Non-finite JSON value: " + value)


def read_json(path):
    try:
        result = json.loads(read_bytes(path, MAX_JSON).decode("utf-8"),
                            object_pairs_hook=pairs, parse_constant=reject_constant)
    except (UnicodeError, json.JSONDecodeError) as exc:
        raise InvalidEvidence("Malformed UTF-8 JSON") from exc
    return obj(result, "JSON document")


def local_file(base, value):
    word(value, "artifact path")
    path = Path(value)
    require(not path.is_absolute() and ".." not in path.parts and "\\" not in value,
            "Artifact paths must stay relative to the manifest")
    full = base / path
    no_symlink(full)
    return full


def artifact(base, record, limit=MAX_ASSET):
    obj(record, "artifact")
    path = local_file(base, record.get("path"))
    data = read_bytes(path, limit)
    expected = sha(record.get("sha256"), "artifact hash")
    require(hashlib.sha256(data).hexdigest() == expected, "Artifact bytes do not match their recorded hash")
    return data


def document(path):
    path = Path(path).absolute()
    data = read_json(path)
    if type(data.get("format_version")) is not int or data["format_version"] != 1:
        raise UnavailableEvidence("Only evidence format_version 1 is supported")
    return path.parent, data


def cli(check):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    args = parser.parse_args()
    try:
        result = check(args.manifest)
    except UnavailableEvidence as exc:
        result = {"status": "unavailable", "reason": str(exc)}
        code = 2
    except (InvalidEvidence, KeyError, TypeError, IndexError, RecursionError, OverflowError) as exc:
        result = {"status": "fail", "reason": str(exc)}
        code = 1
    else:
        code = 0
    print(json.dumps(result, indent=2, allow_nan=False))
    return code

def vec3(value, label):
    array(value, label, 3, 3)
    return [number(x, label) for x in value]


def unique_texts(value, label):
    items = array(value, label)
    for item in items:
        word(item, label)
    require(len(items) == len(set(items)), label + " contains duplicate identities")
    return set(items)


def check(path):
    base, data = document(path)
    contract = obj(data.get("contract"), "contract")
    tolerance = number(contract.get("control_tolerance_m"), "control tolerance", 0)
    max_vertices = integer(contract.get("max_vertices"), "vertex budget", 1)
    max_texture = integer(contract.get("max_decoded_texture_bytes"), "texture budget", 0)
    expected_frame = obj(contract.get("frame"), "expected frame")
    require(expected_frame.get("unit") == "metre", "Records must be normalized to metres")
    require(expected_frame.get("up_axis") in ("X", "Y", "Z"), "Unknown up-axis")
    require(expected_frame.get("handedness") in ("left", "right"), "Unknown handedness")
    word(expected_frame.get("origin_id"), "origin identity")
    mode = contract.get("export_scope")
    require(mode in ("image", "geometry"), "Declare image or geometry export scope")
    source = obj(data.get("source"), "source")
    candidate = obj(data.get("candidate"), "candidate")
    records = []
    for item in (source, candidate):
        asset_bytes = artifact(base, item.get("artifact"))
        inspection_bytes = artifact(base, item.get("inspection"), MAX_JSON)
        try:
            record = json.loads(inspection_bytes.decode("utf-8"), object_pairs_hook=pairs,
                                parse_constant=reject_constant)
        except (UnicodeError, json.JSONDecodeError) as exc:
            raise InvalidEvidence("Malformed inspection JSON") from exc
        obj(record, "inspection")
        require(record.get("artifact_sha256") == hashlib.sha256(asset_bytes).hexdigest(),
                "Inspection is bound to another asset")
        word(record.get("inspector_id"), "inspector identity")
        require(record.get("frame") == expected_frame, "Normalized coordinate frame changed or is unknown")
        for key in ("mesh_count", "vertex_count", "triangle_count", "decoded_texture_bytes"):
            integer(record.get(key), key)
        require(record["vertex_count"] <= max_vertices, "Recorded vertices exceed budget")
        require(record["decoded_texture_bytes"] <= max_texture, "Recorded textures exceed decoded budget")
        for key in ("uv_sha256", "normals_sha256", "materials_sha256"):
            sha(record.get(key), key)
        record["semantic_ids"] = unique_texts(record.get("semantic_ids"), "semantic IDs")
        record["credits"] = unique_texts(record.get("credits"), "credits")
        record["features"] = unique_texts(record.get("features"), "features")
        controls = {}
        for control in array(record.get("world_controls"), "world controls", 1):
            obj(control, "control")
            key = word(control.get("id"), "control identity")
            require(key not in controls, "Duplicate control identity")
            controls[key] = vec3(control.get("position_m"), "control coordinate")
        record["controls"] = controls
        rights = obj(record.get("declared_rights"), "declared rights")
        permission = rights.get(mode)
        if permission == "unknown":
            raise UnavailableEvidence("Requested export permission is unknown")
        require(type(permission) is bool and permission, "Requested export permission is not declared allowed")
        word(rights.get("evidence_ref"), "rights evidence reference")
        records.append(record)
    before, after = records
    for key in ("mesh_count", "vertex_count", "triangle_count", "uv_sha256", "normals_sha256",
                "materials_sha256", "semantic_ids", "features", "declared_rights"):
        require(before[key] == after[key], key + " changed in a preservation-only round trip")
    require(before["credits"].issubset(after["credits"]), "Source credit lost")
    require(before["controls"].keys() == after["controls"].keys(), "Control identities changed")
    errors = []
    for key, point in before["controls"].items():
        other = after["controls"][key]
        error = math.dist(point, other)
        require(math.isfinite(error) and error <= tolerance, "World control exceeds accepted tolerance: " + key)
        errors.append(error)
    return {"status": "pass", "scope": "Artifact-bound inspection-record consistency",
            "controls": len(errors), "max_control_error_m": max(errors),
            "unverified": ["record extraction correctness", "format validity", "rendered appearance",
                           "legal rights", "live resource disposal", "GPU memory"]}


if __name__ == "__main__":
    sys.exit(cli(check))
