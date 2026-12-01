# Independent recheck of graphics/audio helper fixes

## Disposition

**F1, F2 and F3 from `report.md` are resolved in the reviewed snapshot.** The original malformed inputs now produce the expected structured non-pass results, valid baselines retain their successful results, and no new material defect was established in the affected parsing/error-handling paths during this bounded recheck.

Reviewed snapshot: `/workspace/scratch/272a711f8ecb/domain-skills-review/fixed-graphics`.

Review date/runtime: 2026-12-01, Python 3.12.14. All **54 files** listed in `source-sha256.json` were hashed and matched before testing, then matched again after testing. The snapshot was not edited. The hash of `source-sha256.json` itself is:

```text
516312cff47eea2d9c074f72fdd51fc848b7312f18751528a1df4f4eeee7b87e
```

## Original findings rechecked

The exact retained manifests and artifact bytes from the original review were used against the new helper scripts. `fix-recheck-original-probes.json` records every command, manifest hash, exit code, stdout, stderr, Python version, and all verified snapshot hashes.

| Original finding/input | New observed result | Disposition |
| --- | --- | --- |
| F1: 66-byte stereo PCM16 data chunk, including a partial final frame | Exit 1; JSON `fail`; `WAV data contains a partial frame`; empty stderr | Resolved |
| F2: WAV declaring 12-bit samples | Exit 2; JSON `unavailable`; `Only classic uncompressed 16-bit PCM WAV is supported`; empty stderr | Resolved |
| F3: NUL artifact path in each of four helpers | Four exit-1 JSON `fail` results; relative-path validation rejects each input; empty stderr | Resolved |
| F3: 5,000-digit JSON integer in each of four helpers | Four exit-1 JSON `fail` results; `Malformed UTF-8 JSON`; empty stderr | Resolved |
| F3: WAV `fmt ` size `0xffffffff` | Exit 1; JSON `fail`; `WAV chunk payload is truncated`; empty stderr | Resolved |

The four unaltered baselines still exit 0 with JSON `pass`, preserving their scoped outcomes. The audio baseline still reports 16 delivered frames, four gap frames, sample peak 7500 and maximum recorded arrival latency 3 ms. In total, all **15 original probes/baselines** behaved as expected, with no traceback or non-JSON stdout.

## Source review

### WAV payload and precision

`realtime-audio/scripts/check_pcm_timeline.py:148–184` now parses the limited classic RIFF/WAVE format directly. It validates the complete RIFF length, eight-byte chunk headers, payload boundaries and required odd-byte padding before progressing. Chunk offsets advance by at least the header size, including zero-length ancillary chunks. Format/data chunks are required and duplicate recognized chunks are rejected.

The precision/format check at lines 165–173 requires classic PCM, exactly 16 sample bits, the accepted channels/rate, block alignment equal to `channels * 2`, and a consistent byte rate. Only supported 16- or 18-byte format records are accepted. Extensible/other precision records and nonzero format extensions are explicitly unavailable. The divisibility check at line 177 occurs before sample extraction, so a partially filled final frame cannot be rounded away. Line 199 derives the frame count from the complete validated sample payload.

This directly addresses the previous loss of information through `wave.getnframes()` and `wave.getsampwidth()`. The former WAV-reader `RuntimeError` path is absent, and the new unpack operations are preceded by the relevant byte-bound checks. The updated local reference accurately describes the limited classic-PCM profile and distinguishes unsupported empty audio from a measured silent signal.

### Structured malformed-input handling

All four helpers reject NUL in manifest-relative artifact paths at line 104. Their manifest JSON readers normalize ordinary parser `ValueError` at lines 92–98, and their CLI exception handlers catch `ValueError` at line 137. The 3D inspection decoder and game input/replay decoder have the same parser normalization. This retains `InvalidEvidence` handling because it is a `ValueError` subclass, while the separate `UnavailableEvidence` branch still reports exit 2.

The added subprocess regressions assert exit codes, parseable JSON status and absence of traceback for the original NUL/integer cases. Audio's focused regressions cover partial frames with a freshly updated hash/header, unsupported precision, oversized chunks, format alignment/byte rate and empty audio. No unrelated algorithmic changes were present in the four helpers.

## Tests and nearby boundary checks

All tests in the four affected complete packages passed using `python3 -B -I -m unittest discover ... -p 'test_*.py' -v`:

| Package | Passing tests | Raw log |
| --- | ---: | --- |
| procedural-graphics | 13 | `fix-procedural-graphics-tests.txt` |
| 3d-asset-pipeline | 15 | `fix-3d-asset-pipeline-tests.txt` |
| realtime-audio | 20 | `fix-realtime-audio-tests.txt` |
| game-simulation | 14 | `fix-game-simulation-tests.txt` |
| **Total** | **62** | |

An additional **17 bounded CLI cases** checked nearby parser branches introduced or affected by the fixes. Each process had a five-second timeout. Inputs remain in `fix-boundary-inputs`; complete commands and results are in `fix-recheck-boundaries.json`.

- Valid 18-byte PCM format records, correctly padded ancillary chunks before and after the data, and zero-length ancillary chunks all passed with unchanged audio sample/frame diagnostics.
- Duplicate format/data chunks, data before format, missing format/data, an incomplete trailing chunk header, a truncated unknown-chunk payload, missing odd-byte padding and undeclared trailing bytes all returned structured `fail` results.
- Empty audio and an otherwise complete WAVE_FORMAT_EXTENSIBLE record both returned structured `unavailable` results.
- Rehashed 5,000-digit integers inside a 3D inspection artifact, game input artifact, and game replay artifact each returned structured `fail`, confirming that the non-manifest decoder paths are covered too.

All 17 outcomes matched the declared contract. No stderr output or unexpected crash was observed.

## Reviewed source hashes

The four fixed helpers and changed regression/contract files are bound as follows. `fix-source-verification.json` contains the same hashes, the complete changed-file inventory relative to the original snapshot, and the successful post-test hash check. The complete 54-file hash mapping also appears in `fix-recheck-original-probes.json`.

| Snapshot-relative path | SHA-256 |
| --- | --- |
| `procedural-graphics/scripts/check_rgba_tiles.py` | `4f4e1e487c8197af685e55a771bb417ef9806ced5f5d6657c710de17853aa33b` |
| `procedural-graphics/tests/test_evidence.py` | `09fa99b4dfb2187b3ad711cb5ae2d514359fd5a54930da3921db0397959a6f3d` |
| `3d-asset-pipeline/scripts/check_asset_records.py` | `7e3121ab378f6fe7593419e1564a1781aab81a8c6846dbe29fd66e83609704bf` |
| `3d-asset-pipeline/tests/test_evidence.py` | `042a5483864ce7cb6937a0306d37aeef85055b9099275dfbdd16149770db96f8` |
| `game-simulation/scripts/check_replay_traces.py` | `fe6d527400dcc8ecfcdac4a3ac5f1620f7d797663069faeb163e179dbddc304f` |
| `game-simulation/tests/test_evidence.py` | `6f5eff498df0814bd2f13233281c7b6f0e47b0235df2ec794288327f793fd6e2` |
| `realtime-audio/scripts/check_pcm_timeline.py` | `958e3edeae97fc7e91b6134646e4fec9b6b6b3a36a4dad771e65a53d634542d2` |
| `realtime-audio/tests/test_evidence.py` | `268b6be1aedfb2d53f2148be051ae573afc2784061abab36888526a86847db06` |
| `realtime-audio/references/formats-clocks-buffers.md` | `e1a6b331fbaa656fff7f1b943b80bbb0087b2516af9c0ffcb033eb0e30abed3c` |

## Limits

This is a recheck of the three reported issues and concrete regressions around the new parsing/error boundaries. It does not repeat the broad procedural review, claim exhaustive format/security fuzzing, or qualify live renderer, engine, audio-device or provider behavior. Domain operations was not changed in this snapshot and was not retested here. No external report or live operation was used. The explicit reduction to supported classic PCM16 and nonempty delivered audio is documented; unsupported variants are not considered successful signal assessments.
