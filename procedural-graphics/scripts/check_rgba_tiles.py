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
    except (UnicodeError, ValueError) as exc:
        raise InvalidEvidence("Malformed UTF-8 JSON") from exc
    return obj(result, "JSON document")


def local_file(base, value):
    word(value, "artifact path")
    path = Path(value)
    require(not path.is_absolute() and ".." not in path.parts and "\\" not in value and "\x00" not in value,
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
    except (ValueError, KeyError, TypeError, IndexError, RecursionError, OverflowError) as exc:
        result = {"status": "fail", "reason": str(exc)}
        code = 1
    else:
        code = 0
    print(json.dumps(result, indent=2, allow_nan=False))
    return code

def check(path):
    base, data = document(path)
    contract = obj(data.get("contract"), "contract")
    width = integer(contract.get("width"), "width", 1, 8192)
    height = integer(contract.get("height"), "height", 1, 8192)
    require(width * height * 4 <= MAX_ASSET, "RGBA image exceeds checker byte limit")
    require(contract.get("layout") == "rgba8-top-left", "Only top-left RGBA8 records are supported")
    require(contract.get("color_space") == "srgb" and contract.get("alpha") == "straight",
            "Only explicit sRGB straight-alpha records are supported")
    renderer = word(data.get("renderer_id"), "renderer_id")
    revision = word(data.get("source_revision"), "source_revision")
    word(data.get("decoder_id"), "decoder_id")
    recipe = artifact(base, data.get("recipe"), MAX_JSON)
    recipe_hash = hashlib.sha256(recipe).hexdigest()
    reference = obj(data.get("reference"), "reference")
    def bind(record, w, h):
        require(record.get("renderer_id") == renderer, "Renderer identity changed")
        require(record.get("source_revision") == revision, "Source revision changed")
        require(record.get("recipe_sha256") == recipe_hash, "Recipe identity changed")
        require(integer(record.get("width"), "record width", 1) == w and
                integer(record.get("height"), "record height", 1) == h,
                "Recorded pixel dimensions do not match")
        raw = artifact(base, record)
        require(len(raw) == w * h * 4, "RGBA bytes do not match actual dimensions")
        return raw
    original = bind(reference, width, height)
    assembled = bytearray(len(original))
    coverage = bytearray(width * height)
    tiles = array(data.get("tiles"), "tiles", 1, 1024)
    for tile in tiles:
        obj(tile, "tile")
        x = integer(tile.get("x"), "tile x")
        y = integer(tile.get("y"), "tile y")
        tw = integer(tile.get("width"), "tile width", 1)
        th = integer(tile.get("height"), "tile height", 1)
        require(x + tw <= width and y + th <= height, "Tile lies outside output bounds")
        raw = bind(tile, tw, th)
        for row in range(th):
            start = (y + row) * width + x
            require(not any(coverage[start:start + tw]), "Overlapping tile coverage")
            coverage[start:start + tw] = b"\x01" * tw
            assembled[start * 4:(start + tw) * 4] = raw[row * tw * 4:(row + 1) * tw * 4]
    require(all(coverage), "Tile coverage has holes")
    require(assembled == original, "Decoded pixels differ, including alpha or tile boundaries")
    return {"status": "pass", "scope": "Recorded RGBA8 byte parity and identity",
            "width": width, "height": height, "tiles": len(tiles),
            "rgba_sha256": hashlib.sha256(assembled).hexdigest(),
            "unverified": ["actual renderer execution", "visual/colorimetric quality", "host lifecycle", "peak memory"]}


if __name__ == "__main__":
    sys.exit(cli(check))
