#!/usr/bin/env python3
"""Check a declared capture/normalization pair; never fetch or write data."""
import argparse
import hashlib
import json
from datetime import datetime
from pathlib import Path
import re

MAX_BYTES = 1_048_576
SCOPE = "Declared capture hash, identity, revisions, states and clocks only; no live provider, value-mapping, rights or storage verification."


def strict_pairs(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate JSON key")
        result[key] = value
    return result


def reject_constant(value):
    raise ValueError("non-finite JSON number")


def read_json(path):
    with Path(path).open("rb") as handle:
        raw = handle.read(MAX_BYTES + 1)
    if len(raw) > MAX_BYTES:
        raise ValueError("input exceeds 1 MiB")
    obj = json.loads(raw.decode("utf-8"), object_pairs_hook=strict_pairs,
                     parse_constant=reject_constant)
    json.dumps(obj, allow_nan=False)
    return obj, hashlib.sha256(raw).hexdigest()


def obj(value, field):
    if not isinstance(value, dict):
        raise ValueError(field + " must be an object")
    return value


def text(value, field):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(field + " must be a non-empty string")
    return value


def items(value, field):
    if not isinstance(value, list) or len(value) > 10_000:
        raise ValueError(field + " must be an array of at most 10000 rows")
    return value


def instant(value, field, nullable=False):
    if value is None and nullable:
        return None
    if not isinstance(value, str) or not re.fullmatch(
            r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d{1,6})?(?:Z|[+-](?:[01]\d|2[0-3]):[0-5]\d)", value):
        raise ValueError(field + " requires an explicit-offset timestamp (at most microsecond precision)")
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def version(value):
    if type(value) is not int or value != 1:
        raise ValueError("format_version must be integer 1")


def assess(source, normalized, source_sha):
    obj(source, "source")
    obj(normalized, "normalized")
    version(source.get("format_version"))
    version(normalized.get("format_version"))
    provider = text(source.get("provider_id"), "provider_id")
    captured = instant(source.get("captured_at"), "captured_at")
    processed = instant(normalized.get("processed_at"), "processed_at")
    state = source.get("state")
    if state not in {"complete", "partial", "empty", "unavailable", "restricted"}:
        raise ValueError("unsupported source state")
    if normalized.get("source_state") not in {"complete", "partial", "empty", "unavailable", "restricted"}:
        raise ValueError("unsupported normalized source_state")
    declared_hash = normalized.get("source_sha256")
    if not isinstance(declared_hash, str) or not re.fullmatch(r"[0-9a-f]{64}", declared_hash):
        raise ValueError("source_sha256 must be a lowercase SHA-256 digest")
    observations = items(source.get("observations"), "observations")
    if state in {"empty", "unavailable", "restricted"} and observations:
        raise ValueError("this source state cannot contain new observations")
    if state == "complete" and not observations:
        raise ValueError("use empty for a complete zero-observation result")
    expected = {}
    raw_identity = {}
    for row in observations:
        obj(row, "observation")
        key = (provider, text(row.get("id"), "id"), text(row.get("revision"), "revision"))
        if "event_time" not in row:
            raise ValueError("event_time must be explicit, including null for unknown")
        when = instant(row["event_time"], "event_time", nullable=True)
        fingerprint = json.dumps(row, sort_keys=True, ensure_ascii=False,
                                 separators=(",", ":"), allow_nan=False)
        if key in raw_identity and raw_identity[key] != fingerprint:
            raise ValueError("ambiguous source content under one identity/revision")
        raw_identity[key] = fingerprint
        expected[key] = when
    failures = []
    if declared_hash != source_sha:
        failures.append("normalized artifact is bound to another capture hash")
    if normalized["source_state"] != state:
        failures.append("source state changed during normalization")
    if processed < captured:
        failures.append("processed_at precedes captured_at")
    actual = {}
    for row in items(normalized.get("records"), "records"):
        obj(row, "normalized record")
        key = (text(row.get("source_id"), "source_id"),
               text(row.get("record_id"), "record_id"),
               text(row.get("revision"), "revision"))
        if "event_time" not in row:
            raise ValueError("event_time must be explicit, including null for unknown")
        when = instant(row["event_time"], "event_time", nullable=True)
        receipt = instant(row.get("source_captured_at"), "source_captured_at")
        if "enriched_at" in row:
            instant(row["enriched_at"], "enriched_at", nullable=True)
        if key in actual:
            failures.append("duplicate normalized identity/revision")
        actual[key] = when
        if receipt != captured:
            failures.append("source capture time changed during normalization")
    missing = set(expected) - set(actual)
    extra = set(actual) - set(expected)
    if missing:
        failures.append("missing source-qualified identities/revisions")
    if extra:
        failures.append("invented or misqualified identities/revisions")
    for key in set(expected) & set(actual):
        if expected[key] != actual[key]:
            failures.append("event time changed or unknown clock was fabricated")
    return {"status": "conflict" if failures else "pass", "scope": SCOPE,
            "source_sha256": source_sha, "capture_rows": len(observations),
            "unique_source_revisions": len(expected), "normalized_rows": len(normalized["records"]),
            "failures": failures}, 1 if failures else 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source")
    parser.add_argument("normalized")
    args = parser.parse_args()
    try:
        source, digest = read_json(args.source)
        normalized, output_digest = read_json(args.normalized)
        result, code = assess(source, normalized, digest)
        result["normalized_sha256"] = output_digest
    except (OSError, ValueError, TypeError, OverflowError, RecursionError) as error:
        result = {"status": "unavailable", "scope": SCOPE, "error": str(error)}
        code = 2
    print(json.dumps(result, sort_keys=True, allow_nan=False))
    return code


if __name__ == "__main__":
    raise SystemExit(main())
