#!/usr/bin/env python3
"""Reproduce review findings against the immutable source; writes only beside this file."""
from pathlib import Path
import hashlib
import json
import shutil
import struct
import subprocess
import sys

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / "source"
OUT = HERE / "probe-artifacts"
SCRIPTS = {
    "procedural-graphics": "check_rgba_tiles.py",
    "3d-asset-pipeline": "check_asset_records.py",
    "realtime-audio": "check_pcm_timeline.py",
    "game-simulation": "check_replay_traces.py",
}
results = []


def run(package, probe, path):
    command = [sys.executable, "-B", "-I", str(SOURCE / package / "scripts" / SCRIPTS[package]), str(path)]
    done = subprocess.run(command, capture_output=True, text=True, timeout=5)
    result = {
        "package": package,
        "probe": probe,
        "command": command,
        "exit": done.returncode,
        "stdout": done.stdout,
        "stderr": done.stderr,
    }
    results.append(result)
    return result


OUT.mkdir(exist_ok=True)
for package in SCRIPTS:
    base = OUT / package
    shutil.copytree(SOURCE / package / "tests" / "fixtures", base, dirs_exist_ok=True)
    original_manifest = base / "manifest.json"
    run(package, "unaltered-baseline", original_manifest)
    manifest = json.loads(original_manifest.read_text())
    if package == "procedural-graphics":
        manifest["recipe"]["path"] = "invalid\x00.json"
    elif package == "3d-asset-pipeline":
        manifest["source"]["artifact"]["path"] = "invalid\x00.obj"
    elif package == "realtime-audio":
        manifest["wav"]["path"] = "invalid\x00.wav"
    else:
        manifest["inputs"]["path"] = "invalid\x00.json"
    path = base / "nul-path.json"
    path.write_text(json.dumps(manifest))
    run(package, "nul-path", path)
    path = base / "large-integer.json"
    path.write_text('{"format_version":1,"x":' + "9" * 5000 + "}")
    run(package, "large-integer", path)

base = OUT / "realtime-audio"
original = (base / "capture.wav").read_bytes()
assert original[12:16] == b"fmt " and original[36:40] == b"data"


def wav_variant(name, raw):
    wav = base / (name + ".wav")
    wav.write_bytes(raw)
    manifest = json.loads((base / "manifest.json").read_text())
    manifest["wav"] = {"path": wav.name, "sha256": hashlib.sha256(raw).hexdigest()}
    path = base / (name + ".json")
    path.write_text(json.dumps(manifest))
    run("realtime-audio", name, path)


# 16 stereo PCM16 frames occupy 64 bytes; 66 bytes cannot be complete stereo frames.
raw = bytearray(original + b"\x11\x22")
struct.pack_into("<I", raw, 4, len(raw) - 8)
struct.pack_into("<I", raw, 40, len(raw) - 44)
wav_variant("partial-stereo-frame", raw)

# Python wave.getsampwidth() rounds 12 bits up to 2 bytes; PCM16 requires 16 bits.
raw = bytearray(original)
struct.pack_into("<H", raw, 34, 12)
wav_variant("twelve-bits", raw)

# The oversized fmt chunk causes wave._Chunk.seek to raise RuntimeError.
raw = bytearray(original)
struct.pack_into("<I", raw, 16, 0xFFFFFFFF)
wav_variant("oversized-fmt-chunk", raw)

(OUT / "probes.json").write_text(json.dumps({"python": sys.version, "results": results}, indent=2))
for result in results:
    print(json.dumps({
        "package": result["package"],
        "probe": result["probe"],
        "exit": result["exit"],
        "stdout": result["stdout"].strip(),
        "exception": result["stderr"].strip().splitlines()[-1] if result["stderr"] else None,
    }))
