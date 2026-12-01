#!/usr/bin/env python3
"""Verify bounded document/segment/review identities without translating or writing."""
import argparse
from datetime import datetime
import hashlib
import json
import math
from pathlib import Path
import re
import sys

MAX_BYTES = 32 * 1024 * 1024
HASH = re.compile(r"[0-9a-f]{64}")


class InputError(ValueError):
    pass


def pairs(values):
    result = {}
    for key, value in values:
        if key in result:
            raise InputError("duplicate JSON object key")
        result[key] = value
    return result


def finite_float(value):
    number = float(value)
    if not math.isfinite(number):
        raise InputError("non-finite JSON number")
    return number


def parse_json(raw):
    return json.loads(
        raw.decode("utf-8"), object_pairs_hook=pairs, parse_float=finite_float,
        parse_constant=lambda _: (_ for _ in ()).throw(InputError("non-finite JSON number")),
    )


def read_bytes(path):
    if not path.is_file():
        raise InputError("required artifact is not a regular file")
    with path.open("rb") as stream:
        raw = stream.read(MAX_BYTES + 1)
    if len(raw) > MAX_BYTES:
        raise InputError("artifact exceeds 32 MiB limit")
    return raw


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def text(value, name):
    if not isinstance(value, str) or not value.strip():
        raise InputError(name + " must be a nonempty string")
    return value


def hash_value(value, name):
    if not isinstance(value, str) or not HASH.fullmatch(value):
        raise InputError(name + " must be a lowercase SHA-256")
    return value


def obj(value, name):
    if not isinstance(value, dict):
        raise InputError(name + " must be an object")
    return value


def records(value, name):
    if not isinstance(value, list) or not value or len(value) > 10000:
        raise InputError(name + " must contain between 1 and 10000 records")
    return value


def versioned(value, name):
    value = obj(value, name)
    if type(value.get("format_version")) is not int or value["format_version"] != 1:
        raise InputError(name + " has an unsupported format_version")
    return value


def reviewed(record, bindings, label, errors):
    record = obj(record, label + " review")
    if record.get("status") == "draft":
        return False
    if record.get("status") != "reviewed":
        raise InputError("review status must be draft or reviewed")
    text(record.get("reviewer"), "reviewer")
    try:
        stamp = datetime.fromisoformat(text(record.get("reviewed_at"), "reviewed_at").replace("Z", "+00:00"))
    except ValueError as exc:
        raise InputError("reviewed_at must be an ISO datetime") from exc
    if stamp.tzinfo is None or stamp.utcoffset() is None:
        raise InputError("reviewed_at must include a timezone")
    for key, expected in bindings.items():
        actual = record.get(key)
        if key.endswith("sha256"):
            hash_value(actual, key)
        else:
            text(actual, key)
        if actual != expected:
            errors.append(label + ": stale review binding " + key)
    return True


def check(manifest_path):
    manifest_path = Path(manifest_path)
    manifest = versioned(parse_json(read_bytes(manifest_path)), "manifest")
    root = manifest_path.parent.resolve()
    errors = []
    document_id = text(manifest.get("document_id"), "document_id")
    source_language = text(manifest.get("source_language"), "source_language")
    target_language = text(manifest.get("target_language"), "target_language")
    if source_language == target_language:
        raise InputError("source and target languages must differ")
    artifacts, hashes = {}, {}
    for name in ("source", "extraction", "glossary", "translation"):
        ref = obj(manifest.get(name), name + " reference")
        relative = Path(text(ref.get("path"), name + " path"))
        if relative.is_absolute() or ".." in relative.parts:
            raise InputError("artifact references must remain inside the manifest directory")
        path = (root / relative).resolve()
        if not path.is_relative_to(root):
            raise InputError("artifact reference escapes through a symlink")
        raw = read_bytes(path)
        hashes[name] = digest(raw)
        if hash_value(ref.get("sha256"), name + " sha256") != hashes[name]:
            errors.append(name + ": file hash differs")
        artifacts[name] = raw if name == "source" else parse_json(raw)
    extraction = versioned(artifacts["extraction"], "extraction")
    translation = versioned(artifacts["translation"], "translation")
    versioned(artifacts["glossary"], "glossary")
    for name, value in (("extraction", extraction), ("translation", translation)):
        if text(value.get("document_id"), "document_id") != document_id:
            errors.append(name + ": document identity differs")
        if text(value.get("source_language"), "source_language") != source_language:
            errors.append(name + ": source language differs")
    if hash_value(extraction.get("source_sha256"), "extraction source hash") != hashes["source"]:
        errors.append("extraction: source hash differs")
    if text(translation.get("target_language"), "target_language") != target_language:
        errors.append("translation: target language differs")
    extraction_reviewed = reviewed(
        manifest.get("extraction_review"),
        {"source_sha256": hashes["source"], "extraction_sha256": hashes["extraction"]},
        "extraction", errors,
    )
    source_segments = records(extraction.get("segments"), "source segments")
    target_segments = records(translation.get("segments"), "target segments")
    sources, source_ids = {}, []
    for segment in source_segments:
        segment = obj(segment, "source segment")
        key = text(segment.get("id"), "segment id")
        if key in sources:
            errors.append(key + ": duplicate source segment id")
        source_ids.append(key)
        source_text = text(segment.get("text"), "source text")
        kind = text(segment.get("kind"), "source segment kind")
        if kind not in {"heading", "paragraph", "table", "caption", "footnote", "list"}:
            raise InputError("unsupported source segment kind")
        anchor = obj(segment.get("anchor"), "segment anchor")
        if "page" not in anchor and "locator" not in anchor:
            raise InputError("segment needs a page or source locator")
        if "page" in anchor and (type(anchor["page"]) is not int or anchor["page"] < 1):
            raise InputError("page must be a positive integer")
        if "locator" in anchor:
            text(anchor["locator"], "source locator")
        sources[key] = digest(source_text.encode("utf-8"))
    target_ids, review_count = [], 0
    for segment in target_segments:
        segment = obj(segment, "target segment")
        key = text(segment.get("id"), "target segment id")
        target_ids.append(key)
        target_text = text(segment.get("text"), "target text")
        source_hash = hash_value(segment.get("source_text_sha256"), "source_text_sha256")
        if key not in sources:
            errors.append(key + ": unknown target segment")
        elif source_hash != sources[key]:
            errors.append(key + ": target bound to stale source text")
        bindings = {
            "source_sha256": hashes["source"],
            "extraction_sha256": hashes["extraction"],
            "source_text_sha256": sources.get(key, source_hash),
            "target_text_sha256": digest(target_text.encode("utf-8")),
            "glossary_sha256": hashes["glossary"],
            "target_language": target_language,
        }
        review_count += reviewed(segment.get("review"), bindings, key, errors)
    if len(set(target_ids)) != len(target_ids):
        errors.append("duplicate target segment id")
    if set(target_ids) != set(source_ids):
        errors.append("source/target segment coverage differs")
    elif target_ids != source_ids:
        errors.append("source/target reading order differs")
    return {
        "status": "fail" if errors else "pass",
        "scope": "supplied artifact hashes, segment alignment and recorded review bindings",
        "segments": len(source_segments),
        "recorded_extraction_review": extraction_reviewed,
        "recorded_target_reviews": review_count,
        "drafts": len(target_segments) - review_count,
        "errors": errors,
        "unverified": ["extraction fidelity", "linguistic quality", "review authenticity",
                       "adaptation/publication rights", "rendered exports"],
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    args = parser.parse_args(argv)
    try:
        result = check(args.manifest)
        code = 0 if result["status"] == "pass" else 1
    except RecursionError:
        result, code = {"status": "unavailable", "reason": "evidence nesting exceeds supported depth"}, 2
    except (ValueError, OSError, UnicodeError) as exc:
        result, code = {"status": "unavailable", "reason": str(exc)}, 2
    print(json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False))
    return code


if __name__ == "__main__":
    sys.exit(main())
