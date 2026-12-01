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

import struct


def pcm16_samples(raw, rate, channels):
    """Validate complete classic RIFF/WAVE chunks before reading PCM16 samples."""
    require(len(raw) >= 12 and raw[:4] == b"RIFF" and raw[8:12] == b"WAVE",
            "Malformed or unsupported RIFF/WAVE header")
    end = struct.unpack_from("<I", raw, 4)[0] + 8
    require(end == len(raw), "WAV RIFF length is truncated or has undeclared trailing bytes")
    offset = 12
    format_seen = False
    samples = None
    while offset < end:
        require(offset + 8 <= end, "WAV chunk header is truncated")
        kind = raw[offset:offset + 4]
        size = struct.unpack_from("<I", raw, offset + 4)[0]
        start, stop = offset + 8, offset + 8 + size
        require(stop <= end, "WAV chunk payload is truncated")
        if kind == b"fmt ":
            require(not format_seen and size >= 16, "Invalid or duplicate WAV format chunk")
            tag, actual_channels, actual_rate, byte_rate, alignment, bits = struct.unpack_from("<HHIIHH", raw, start)
            if tag != 1 or bits != 16 or size not in (16, 18):
                raise UnavailableEvidence("Only classic uncompressed 16-bit PCM WAV is supported")
            if size == 18 and struct.unpack_from("<H", raw, start + 16)[0] != 0:
                raise UnavailableEvidence("WAV format extensions are unsupported")
            require(actual_channels == channels and actual_rate == rate,
                    "WAV format differs from the accepted contract")
            require(alignment == channels * 2 and byte_rate == rate * alignment,
                    "WAV block alignment or byte rate contradicts PCM16 format")
            format_seen = True
        elif kind == b"data":
            require(format_seen and samples is None, "Missing format or duplicate WAV data chunk")
            require(size % (channels * 2) == 0, "WAV data contains a partial frame")
            samples = raw[start:stop]
        offset = stop + (size % 2)
        require(offset <= end, "WAV chunk padding is truncated")
    require(format_seen and samples is not None, "WAV format or data chunk is missing")
    if not samples:
        raise UnavailableEvidence("No delivered PCM frames available for signal assessment")
    return samples


def check(path):
    base, data = document(path)
    contract = obj(data.get("contract"), "contract")
    rate = integer(contract.get("sample_rate"), "sample rate", 1, 384000)
    channels = integer(contract.get("channels"), "channels", 1, 8)
    captured_span = integer(contract.get("captured_frame_span"), "captured frame span", 1)
    clock = word(contract.get("clock_id"), "clock identity")
    session = word(contract.get("session_id"), "session identity")
    origin = number(contract.get("origin_ms"), "clock origin")
    limit = number(contract.get("max_arrival_latency_ms"), "latency bound", 0)
    raw = artifact(base, data.get("wav"))
    samples = pcm16_samples(raw, rate, channels)
    frames = len(samples) // (channels * 2)
    blocks = array(data.get("blocks"), "blocks", 1)
    end = 0
    received_frames = 0
    gaps = 0
    max_latency = 0
    last_arrival = -math.inf
    for block in blocks:
        obj(block, "block")
        require(block.get("session_id") == session, "Block belongs to another session")
        if block.get("clock_id") != clock:
            raise UnavailableEvidence("Cross-clock comparison needs an independently verified mapping")
        start = integer(block.get("start_frame"), "start frame")
        count = integer(block.get("frames"), "block frames", 1)
        require(start == end, "Undeclared gap, overlap or reordered source frames")
        end = start + count
        kind = block.get("kind")
        require(kind in ("data", "gap"), "Unknown block kind")
        if kind == "gap":
            word(block.get("reason"), "gap reason")
            gaps += count
            continue
        received_frames += count
        arrival = number(block.get("arrival_ms"), "arrival time")
        require(arrival >= last_arrival, "Arrival clock moved backward")
        latency = arrival - (origin + end * 1000 / rate)
        require(latency >= -1e-9, "Arrival precedes capture completion in the declared clock")
        require(latency <= limit + 1e-9, "Recorded arrival latency exceeds the accepted bound")
        max_latency = max(max_latency, max(0, latency))
        last_arrival = arrival
    require(received_frames == frames, "WAV frames do not reconcile with delivered timeline blocks")
    require(end == captured_span, "Source frame span differs from accepted acquisition interval")
    peak = 0
    rails = 0
    for (sample,) in struct.iter_unpack("<h", samples):
        peak = max(peak, abs(sample))
        rails += sample in (-32768, 32767)
    return {"status": "pass", "scope": "PCM16 WAV and recorded single-clock frame accounting",
            "delivered_frames": frames, "gap_frames": gaps, "sample_peak_integer": peak,
            "rail_samples": rails, "max_recorded_arrival_latency_ms": max_latency,
            "unverified": ["capture clock truth", "real-time scheduling", "resampling quality",
                           "speech quality", "device playback", "power"]}


if __name__ == "__main__":
    sys.exit(cli(check))
