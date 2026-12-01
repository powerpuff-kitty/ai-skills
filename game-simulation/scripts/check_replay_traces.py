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

def finite_tree(value):
    if isinstance(value, dict):
        for child in value.values():
            finite_tree(child)
    elif isinstance(value, list):
        for child in value:
            finite_tree(child)
    elif isinstance(value, float):
        require(math.isfinite(value), "State contains non-finite numeric data")
    elif value is not None and type(value) not in (int, bool, str):
        raise InvalidEvidence("Unsupported state value")


def decoded_artifact(base, descriptor):
    raw = artifact(base, descriptor, MAX_JSON)
    try:
        value = json.loads(raw.decode("utf-8"), object_pairs_hook=pairs, parse_constant=reject_constant)
    except (UnicodeError, json.JSONDecodeError) as exc:
        raise InvalidEvidence("Malformed replay/input JSON") from exc
    finite_tree(value)
    return obj(value, "record")


def check(path):
    base, data = document(path)
    contract = obj(data.get("contract"), "contract")
    hz = number(contract.get("simulation_hz"), "simulation rate", 0)
    require(hz > 0, "Simulation rate must be positive")
    seed = integer(contract.get("seed"), "seed")
    build = word(contract.get("build_id"), "build identity")
    final_state = obj(contract.get("accepted_final_state"), "accepted final state")
    finite_tree(final_state)
    inputs = decoded_artifact(base, data.get("inputs"))
    events = {}
    for event in array(inputs.get("edges"), "input edges"):
        obj(event, "edge")
        key = word(event.get("id"), "edge identity")
        require(key not in events, "Duplicate input edge identity")
        events[key] = integer(event.get("step"), "input step")
    expected_rewards = []
    for reward in array(contract.get("durable_reward_keys"), "durable reward keys"):
        expected_rewards.append(word(reward, "reward key"))
    require(len(expected_rewards) == len(set(expected_rewards)), "Duplicate accepted reward key")
    source_input_hash = data["inputs"]["sha256"]
    reference_states = None
    run_ids = set()
    runs = array(data.get("runs"), "runs", 2, 32)
    for descriptor in runs:
        trace = decoded_artifact(base, descriptor)
        run_id = word(trace.get("run_id"), "run identity")
        require(run_id not in run_ids, "Duplicate run identity")
        run_ids.add(run_id)
        word(trace.get("render_cadence"), "render cadence description")
        require(trace.get("input_sha256") == source_input_hash, "Trace uses another input recording")
        require(number(trace.get("simulation_hz"), "trace simulation rate", 0) == hz and
                integer(trace.get("seed"), "trace seed") == seed and trace.get("build_id") == build,
                "Replay environment identity changed")
        states = []
        consumed = {}
        rewards = []
        for expected_step, sample in enumerate(array(trace.get("steps"), "steps", 1)):
            obj(sample, "sample")
            require(integer(sample.get("step"), "sample step") == expected_step,
                    "Missing, repeated or reordered simulation step")
            state = obj(sample.get("state"), "state")
            states.append(json.dumps(state, sort_keys=True, separators=(",", ":"), allow_nan=False))
            for edge in array(sample.get("consumed_edges"), "consumed edges"):
                word(edge, "consumed edge")
                require(edge in events, "Consumed an unrecorded input edge")
                require(edge not in consumed, "Input edge consumed more than once")
                require(events[edge] == expected_step, "Input edge consumed at another accepted step")
                consumed[edge] = expected_step
            for reward in array(sample.get("durable_rewards"), "durable rewards"):
                rewards.append(word(reward, "durable reward"))
        require(consumed == events, "Input edges were lost")
        require(len(rewards) == len(set(rewards)), "Durable reward applied more than once")
        require(set(rewards) == set(expected_rewards), "Durable rewards differ from accepted contract")
        require(states[-1] == json.dumps(final_state, sort_keys=True, separators=(",", ":"), allow_nan=False),
                "Final state differs from independent accepted expectation")
        if reference_states is None:
            reference_states = states
        else:
            require(states == reference_states, "Simulation states differ across recorded runs")
    return {"status": "pass", "scope": "Recorded replay equality and explicit event/final-state expectations",
            "runs": len(runs), "steps_per_run": len(reference_states), "edges_per_run": len(events),
            "unverified": ["engine execution", "physics correctness beyond supplied expectations",
                           "cross-platform determinism", "touch/controller comfort", "device frame time"]}


if __name__ == "__main__":
    sys.exit(cli(check))
