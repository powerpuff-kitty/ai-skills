#!/usr/bin/env python3
"""Score supplied exact-fact/classification captures; make no model or network calls."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import re
import sys

MAX_BYTES = 8 * 1024 * 1024
HASH = re.compile(r"[0-9a-f]{64}")
OUTCOMES = {"success", "refusal", "timeout", "cancelled", "error"}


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
        raise InputError("required evidence is not a regular file")
    with path.open("rb") as stream:
        raw = stream.read(MAX_BYTES + 1)
    if len(raw) > MAX_BYTES:
        raise InputError("evidence file exceeds 8 MiB limit")
    return json.loads(
        raw.decode("utf-8"), object_pairs_hook=pairs, parse_float=finite_float,
        parse_constant=lambda _: (_ for _ in ()).throw(InputError("non-finite JSON number")),
    )


def digest(value):
    raw = json.dumps(value, ensure_ascii=False, sort_keys=True,
                     separators=(",", ":"), allow_nan=False).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


def text(value, name):
    if not isinstance(value, str) or not value.strip():
        raise InputError(name + " must be a nonempty string")
    return value


def obj(value, name):
    if not isinstance(value, dict):
        raise InputError(name + " must be an object")
    return value


def versioned(value, name):
    value = obj(value, name)
    if type(value.get("format_version")) is not int or value["format_version"] != 1:
        raise InputError(name + " has an unsupported format_version")
    return value


def records(value, name):
    if not isinstance(value, list) or not value or len(value) > 10000:
        raise InputError(name + " must contain between 1 and 10000 records")
    return value


def hash_value(value, name):
    if not isinstance(value, str) or not HASH.fullmatch(value):
        raise InputError(name + " must be a lowercase SHA-256")
    return value


def number(value, name):
    if type(value) not in (int, float):
        raise InputError(name + " must be a finite nonnegative number, not a boolean")
    try:
        finite = math.isfinite(value)
    except OverflowError as exc:
        raise InputError(name + " is outside the supported numeric range") from exc
    if not finite or value < 0:
        raise InputError(name + " must be finite and nonnegative")
    return value


def typed_equal(actual, expected):
    if type(actual) is not type(expected):
        return False
    if isinstance(expected, dict):
        return actual.keys() == expected.keys() and all(
            typed_equal(actual[key], value) for key, value in expected.items()
        )
    if isinstance(expected, list):
        return len(actual) == len(expected) and all(
            typed_equal(a, b) for a, b in zip(actual, expected)
        )
    return actual == expected


def summary(values):
    if not values:
        return {"observed_count": 0, "mean": None, "max": None}
    try:
        average = math.fsum(value / len(values) for value in values)
    except OverflowError as exc:
        raise InputError("measurement aggregate exceeds supported numeric range") from exc
    if not math.isfinite(average):
        raise InputError("measurement aggregate is non-finite")
    return {"observed_count": len(values), "mean": average, "max": max(values)}


def evaluate(suite, runs):
    suite = versioned(suite, "suite")
    text(suite.get("dataset_id"), "dataset_id")
    text(suite.get("evaluator_id"), "evaluator_id")
    text(suite.get("declared_split"), "declared_split")
    cases = records(suite.get("cases"), "cases")
    expected, inputs = {}, {}
    for case in cases:
        case = obj(case, "case")
        key = text(case.get("id"), "case id")
        if key in expected:
            raise InputError("duplicate case id")
        if "input" not in case:
            raise InputError("case input is missing")
        kind = text(case.get("kind"), "case kind")
        if kind not in {"facts", "classification"}:
            raise InputError("unsupported case kind")
        expected_status = text(case.get("expected_status"), "expected_status")
        if expected_status not in OUTCOMES:
            raise InputError("unsupported expected_status")
        if case["expected_status"] == "success":
            output = case.get("expected_output")
            if case["kind"] == "facts":
                obj(output, "expected fact output")
            else:
                text(output, "expected classification label")
        expected[key], inputs[key] = case, digest(case["input"])
    acceptance = obj(suite.get("acceptance"), "acceptance")
    if set(acceptance) - {"minimum_case_pass_rate", "max_latency_ms", "max_cost_usd_per_case"}:
        raise InputError("unsupported acceptance gate")
    minimum = number(acceptance.get("minimum_case_pass_rate"), "minimum_case_pass_rate")
    if minimum > 1:
        raise InputError("minimum_case_pass_rate must be at most 1")
    for name in ("max_latency_ms", "max_cost_usd_per_case"):
        if name in acceptance:
            number(acceptance[name], name)
    records(runs, "runs")
    run_ids, observation_ids, output_runs = set(), set(), []
    suite_hash = digest(suite)
    for run in runs:
        run = versioned(run, "run")
        run_id = text(run.get("run_id"), "run_id")
        if run_id in run_ids:
            raise InputError("duplicate run_id; a reused run is not an independent trial")
        run_ids.add(run_id)
        if hash_value(run.get("suite_sha256"), "suite_sha256") != suite_hash:
            raise InputError("run is bound to a different suite revision")
        configuration = obj(run.get("configuration"), "configuration")
        for field in ("provider", "model_id", "revision", "runtime"):
            text(configuration.get(field), field)
        for field in ("prompt_sha256", "preprocessing_sha256"):
            hash_value(configuration.get(field), field)
        if hash_value(run.get("configuration_sha256"), "configuration_sha256") != digest(configuration):
            raise InputError("run configuration identity differs")
        seen, failures, resource_failures, unavailable = set(), [], [], []
        latency, cost = [], []
        for observation in records(run.get("observations"), "observations"):
            observation = obj(observation, "observation")
            obs_id = text(observation.get("observation_id"), "observation_id")
            if obs_id in observation_ids:
                raise InputError("duplicate observation_id; capture reused in comparison")
            observation_ids.add(obs_id)
            key = text(observation.get("case_id"), "observation case_id")
            if key not in expected or key in seen:
                raise InputError("unknown or duplicate observation case_id")
            seen.add(key)
            if hash_value(observation.get("input_sha256"), "input_sha256") != inputs[key]:
                raise InputError("observation is bound to a different input")
            status = text(observation.get("status"), "observed status")
            if status not in OUTCOMES:
                raise InputError("unsupported observed status")
            case = expected[key]
            reasons = []
            if status != case["expected_status"]:
                reasons.append("outcome differs")
            elif status == "success":
                if "output" not in observation or not typed_equal(observation["output"], case["expected_output"]):
                    reasons.append("task output differs despite any schema/transport success")
            elif observation.get("output") is not None:
                reasons.append("non-success observation retains a stale output")
            for field, gate, values in (
                ("latency_ms", "max_latency_ms", latency),
                ("cost_usd", "max_cost_usd_per_case", cost),
            ):
                value = observation.get(field)
                if value is None:
                    if gate in acceptance:
                        unavailable.append({"case_id": key, "missing_measurement": field})
                else:
                    value = number(value, field)
                    values.append(value)
                    if gate in acceptance and value > acceptance[gate]:
                        resource_failures.append({
                            "case_id": key, "metric": field,
                            "observed": value, "limit": acceptance[gate],
                        })
            if reasons:
                failures.append({"case_id": key, "reasons": reasons, "observed_status": status})
        if seen != set(expected):
            raise InputError("missing observations; failures must remain in the denominator")
        passed = len(cases) - len(failures)
        rate = passed / len(cases)
        status = "unavailable" if unavailable else (
            "pass" if rate >= minimum and not resource_failures else "fail"
        )
        output_runs.append({
            "run_id": run_id, "status": status, "configuration": configuration,
            "cases_attempted": len(cases), "cases_passed": passed,
            "case_pass_rate": rate, "failures": failures,
            "resource_failures": resource_failures,
            "latency_ms": summary(latency), "cost_usd": summary(cost),
            "missing_required_measurements": unavailable,
        })
    statuses = {run["status"] for run in output_runs}
    overall = "unavailable" if "unavailable" in statuses else ("fail" if "fail" in statuses else "pass")
    return {
        "status": overall, "suite_sha256": suite_hash,
        "scope": "provided exact-fact/classification captures and declared gates",
        "runs": output_runs,
        "unverified": ["provider-call authenticity", "held-out independence",
                       "dataset representativeness", "free-form semantic quality",
                       "live adapter/runtime behavior", "general model superiority"],
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("suite", type=Path)
    parser.add_argument("runs", type=Path, nargs="+")
    args = parser.parse_args(argv)
    try:
        result = evaluate(read_json(args.suite), [read_json(path) for path in args.runs])
        code = {"pass": 0, "fail": 1, "unavailable": 2}[result["status"]]
    except RecursionError:
        result, code = {"status": "unavailable", "reason": "evidence nesting exceeds supported depth"}, 2
    except (ValueError, OSError, UnicodeError) as exc:
        result, code = {"status": "unavailable", "reason": str(exc)}, 2
    print(json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False))
    return code


if __name__ == "__main__":
    sys.exit(main())
