#!/usr/bin/env python3
"""Read-only checks for the documented flat-message interchange, not language QA."""
import argparse
from datetime import datetime
import hashlib
import json
import math
from pathlib import Path
import re
import sys

MAX_BYTES = 2 * 1024 * 1024
TOKEN = re.compile(r"\{\{([A-Za-z_][A-Za-z_0-9]*|[0-9]+)\}\}")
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


def read_json(path):
    path = Path(path)
    if not path.is_file():
        raise InputError("input is not a readable regular file")
    with path.open("rb") as stream:
        data = stream.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise InputError("input exceeds 2 MiB limit")
    return json.loads(
        data.decode("utf-8"), object_pairs_hook=pairs, parse_float=finite_float,
        parse_constant=lambda _: (_ for _ in ()).throw(InputError("non-finite JSON number")),
    )


def digest(value):
    return hashlib.sha256(
        json.dumps(value, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    ).hexdigest()


def text(value, name):
    if not isinstance(value, str) or not value.strip():
        raise InputError(name + " must be a nonempty string")
    return value


def hash_value(value, name):
    if not isinstance(value, str) or not HASH.fullmatch(value):
        raise InputError(name + " must be a lowercase SHA-256")
    return value


def object_value(value, name):
    if not isinstance(value, dict):
        raise InputError(name + " must be an object")
    return value


def list_value(value, name):
    if not isinstance(value, list):
        raise InputError(name + " must be an array")
    return value


def placeholders(value):
    remaining = TOKEN.sub("", value)
    if "{" in remaining or "}" in remaining:
        raise InputError("unsupported message syntax; use the native compiler")
    return set(TOKEN.findall(value))


def review_time(value):
    value = text(value, "reviewed_at")
    try:
        result = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise InputError("reviewed_at must be an ISO datetime") from exc
    if result.tzinfo is None or result.utcoffset() is None:
        raise InputError("reviewed_at must include a timezone")


def check(data):
    data = object_value(data, "catalogue")
    if type(data.get("format_version")) is not int or data["format_version"] != 1:
        raise InputError("unsupported format_version")
    source_locale = text(data.get("source_locale"), "source_locale")
    locales = list_value(data.get("target_locales"), "target_locales")
    if not locales or any(not isinstance(x, str) or not x.strip() for x in locales):
        raise InputError("target_locales must contain nonempty strings")
    if len(set(locales)) != len(locales) or source_locale in locales:
        raise InputError("target_locales must be unique and exclude source_locale")
    entries = list_value(data.get("messages"), "messages")
    if not entries or len(entries) > 2000:
        raise InputError("messages must contain between 1 and 2000 entries")
    errors, seen = [], set()
    reviewed = drafts = 0
    for entry in entries:
        entry = object_value(entry, "message")
        key = text(entry.get("id"), "message id")
        if key in seen:
            errors.append(f"{key}: duplicate message id")
        seen.add(key)
        context = text(entry.get("context"), "context")
        source = text(entry.get("source"), "source")
        source_hash = hash_value(entry.get("source_sha256"), "source_sha256")
        current_hash = digest([key, context, source])
        if source_hash != current_hash:
            errors.append(f"{key}: stale source/context identity")
        required = placeholders(source)
        protected = list_value(entry.get("protected_tokens"), "protected_tokens")
        if any(not isinstance(x, str) or not x for x in protected):
            raise InputError("protected_tokens must contain nonempty strings")
        if len(set(protected)) != len(protected):
            raise InputError("protected_tokens must be unique")
        if any(x not in source for x in protected):
            errors.append(f"{key}: protected token absent from source")
        targets = list_value(entry.get("targets"), "targets")
        target_locales = []
        for target in targets:
            target = object_value(target, "target")
            locale = text(target.get("locale"), "target locale")
            target_locales.append(locale)
            label = f"{key}/{locale}"
            translated = text(target.get("text"), "target text")
            target_source = hash_value(target.get("source_sha256"), "target source_sha256")
            if target_source != current_hash:
                errors.append(label + ": stale translation source identity")
            if placeholders(translated) != required:
                errors.append(label + ": interpolation parameters differ")
            if any(x not in translated for x in protected):
                errors.append(label + ": protected token missing")
            method = text(target.get("method"), "translation method")
            if method not in {"authored", "machine-assisted", "imported"}:
                raise InputError("unsupported translation method")
            review = object_value(target.get("review"), "review")
            if review.get("status") == "draft":
                drafts += 1
            elif review.get("status") == "reviewed":
                reviewed += 1
                text(review.get("reviewer"), "reviewer")
                review_time(review.get("reviewed_at"))
                if hash_value(review.get("source_sha256"), "review source hash") != current_hash:
                    errors.append(label + ": stale review source/context")
                expected_target = digest([locale, translated])
                if hash_value(review.get("target_sha256"), "review target hash") != expected_target:
                    errors.append(label + ": stale review target/locale")
            else:
                raise InputError("review status must be draft or reviewed")
        if len(set(target_locales)) != len(target_locales):
            errors.append(f"{key}: duplicate target locale")
        if set(target_locales) != set(locales):
            errors.append(f"{key}: target locale coverage differs")
    return {
        "status": "fail" if errors else "pass",
        "scope": "supplied flat-message identity, interpolation and review bindings",
        "messages": len(entries),
        "recorded_reviews": reviewed,
        "drafts": drafts,
        "errors": errors,
        "unverified": ["linguistic quality", "review authenticity", "native message compilation",
                       "application coverage", "SSR/browser/native runtime behavior"],
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("catalogue", type=Path)
    args = parser.parse_args(argv)
    try:
        result = check(read_json(args.catalogue))
        code = 0 if result["status"] == "pass" else 1
    except RecursionError:
        result, code = {"status": "unavailable", "reason": "evidence nesting exceeds supported depth"}, 2
    except (ValueError, OSError, UnicodeError) as exc:
        result, code = {"status": "unavailable", "reason": str(exc)}, 2
    print(json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False))
    return code


if __name__ == "__main__":
    sys.exit(main())
