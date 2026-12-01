#!/usr/bin/env python3
"""Compare supplied DNS RRsets against a hash-bound, declared change plan."""
import argparse
import copy
import hashlib
import json
from pathlib import Path
import re

MAX_BYTES = 1_048_576
SCOPE = "Declared offline RRset delta only; no live DNS, delegation, DNSSEC, TLS, mail delivery or authorization verification."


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
    data = json.loads(raw.decode("utf-8"), object_pairs_hook=strict_pairs,
                      parse_constant=reject_constant)
    json.dumps(data, allow_nan=False)
    return data, hashlib.sha256(raw).hexdigest()


def array(value, field):
    if not isinstance(value, list) or len(value) > 10000:
        raise ValueError(field + " must be an array of at most 10000 items")
    return value


def version(data):
    if not isinstance(data, dict) or type(data.get("format_version")) is not int or data["format_version"] != 1:
        raise ValueError("format_version must be integer 1")


def owner(value):
    if not isinstance(value, str) or not value.endswith(".") or value != value.strip():
        raise ValueError("names must be absolute ASCII names with a trailing dot")
    result = value.lower()
    labels = result[:-1].split(".")
    if len(result) > 254 or not labels or any(not re.fullmatch(r"[a-z0-9_*-]{1,63}", label) for label in labels):
        raise ValueError("unsupported DNS name; normalize IDNs explicitly")
    if any("*" in label for label in labels[1:]) or ("*" in labels[0] and labels[0] != "*"):
        raise ValueError("wildcard must be a complete leftmost label")
    return result


def record_type(value):
    if not isinstance(value, str) or not re.fullmatch(r"[A-Za-z][A-Za-z0-9]{0,15}", value):
        raise ValueError("unsupported DNS type")
    return value.upper()


def key_for(name, kind, zone):
    name = owner(name)
    if name != zone and not name.endswith("." + zone):
        raise ValueError("owner is outside the declared zone")
    return name, record_type(kind)


def values(value):
    value = array(value, "values")
    if not value or any(not isinstance(x, str) or not x for x in value) or len(set(value)) != len(value):
        raise ValueError("values must be distinct non-empty opaque strings")
    return sorted(value)


def canonical_record(row, zone):
    if not isinstance(row, dict) or set(row) - {"name", "type", "ttl", "values", "attributes"}:
        raise ValueError("unsupported record fields")
    name, kind = key_for(row.get("name"), row.get("type"), zone)
    ttl = row.get("ttl")
    if type(ttl) is not int or not 0 <= ttl <= 2147483647:
        raise ValueError("ttl must be an integer from 0 to 2147483647")
    attributes = row.get("attributes", {})
    if not isinstance(attributes, dict) or any(not isinstance(k, str) or not k for k in attributes):
        raise ValueError("attributes must be an object")
    json.dumps(attributes, allow_nan=False)
    return {"name": name, "type": kind, "ttl": ttl,
            "values": values(row.get("values")), "attributes": attributes}


def snapshot(data):
    version(data)
    zone = owner(data.get("zone"))
    if "*" in zone:
        raise ValueError("zone cannot be a wildcard")
    result = {}
    for row in array(data.get("records"), "records"):
        record = canonical_record(row, zone)
        key = (record["name"], record["type"])
        if key in result:
            raise ValueError("duplicate owner/type RRset")
        result[key] = record
    return zone, result


def assess(before, after, plan, before_sha):
    zone, old = snapshot(before)
    target_zone, proposed = snapshot(after)
    version(plan)
    if owner(plan.get("zone")) != zone or target_zone != zone:
        raise ValueError("before, after and plan must name the same zone")
    digest = plan.get("before_sha256")
    if not isinstance(digest, str) or not re.fullmatch(r"[0-9a-f]{64}", digest):
        raise ValueError("before_sha256 must be a lowercase SHA-256 digest")
    failures = []
    if digest != before_sha:
        failures.append("before snapshot changed since the plan was prepared")
    expected = copy.deepcopy(old)
    seen = set()
    for change in array(plan.get("changes"), "changes"):
        if not isinstance(change, dict):
            raise ValueError("change must be an object")
        action = change.get("action")
        if action == "set":
            if set(change) != {"action", "record"}:
                raise ValueError("set requires only action and complete record")
            record = canonical_record(change["record"], zone)
            key = (record["name"], record["type"])
            expected[key] = record
        elif action in {"remove", "add_values"}:
            allowed = {"action", "name", "type"} | ({"values"} if action == "add_values" else set())
            if set(change) != allowed:
                raise ValueError("unsupported change fields")
            key = key_for(change["name"], change["type"], zone)
            if key not in old:
                raise ValueError("remove/add_values requires an existing RRset")
            if action == "remove":
                del expected[key]
            else:
                expected[key]["values"] = sorted(set(old[key]["values"]) | set(values(change["values"])))
        else:
            raise ValueError("unsupported change action")
        if key in seen:
            raise ValueError("use one explicit operation per owner/type RRset")
        seen.add(key)
    mismatches = []
    for key in sorted(set(expected) | set(proposed)):
        if json.dumps(expected.get(key), sort_keys=True, allow_nan=False) != json.dumps(proposed.get(key), sort_keys=True, allow_nan=False):
            mismatches.append({"name": key[0], "type": key[1]})
    if mismatches:
        failures.append("proposed RRsets differ from the declared exact delta")
    by_owner = {}
    for (name, kind), record in proposed.items():
        by_owner.setdefault(name, set()).add(kind)
        if kind == "CNAME" and len(record["values"]) != 1:
            failures.append("CNAME must have exactly one target")
        if kind == "CNAME" and name == zone:
            failures.append("apex CNAME/flattening requires a provider-specific review outside this wire-style RRset check")
    for name, kinds in by_owner.items():
        if "CNAME" in kinds and kinds - {"CNAME", "RRSIG", "NSEC"}:
            failures.append("CNAME coexists with another data type at " + name)
    return {"status": "conflict" if failures else "pass", "scope": SCOPE,
            "before_sha256": before_sha, "zone": zone,
            "declared_rrset_changes": len(seen), "mismatched_rrsets": mismatches,
            "failures": failures}, 1 if failures else 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before")
    parser.add_argument("after")
    parser.add_argument("plan")
    args = parser.parse_args()
    try:
        before, digest = read_json(args.before)
        after, after_hash = read_json(args.after)
        plan, plan_hash = read_json(args.plan)
        result, code = assess(before, after, plan, digest)
        result.update(after_sha256=after_hash, plan_sha256=plan_hash)
    except (OSError, ValueError, TypeError, OverflowError, RecursionError) as error:
        result = {"status": "unavailable", "scope": SCOPE, "error": str(error)}
        code = 2
    print(json.dumps(result, sort_keys=True, allow_nan=False))
    return code


if __name__ == "__main__":
    raise SystemExit(main())
