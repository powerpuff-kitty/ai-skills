# Simulation change record

- Task, accepted gameplay rules and existing authorization:
- Source/build, baseline failures and preserved local edits:
- Initial state, seed/RNG/configuration and input recording/hash:
- Authoritative simulation/render/collision/input/persistence owners:
- Timing, catch-up/overload policy, edge/held input and ordering:
- Pause/interruption/device-loss/resume behavior:
- Checkpoint schema/state, discarded transients and presentation generation:
- Replayable rewards versus durable effects and idempotency boundary:
- Independent expected results and declared equality/tolerance envelope:

| Layer | Commands/input/environment and observations | Remaining gap |
| --- | --- | --- |
| Headless behavior and broken variants | Not run | |
| Recorded trace reconciliation | Not run | |
| Engine/render/input integration | Not run | |
| Physical-device comfort/frame time/thermal behavior | Not run | |

Matching traces establish only their declared comparison. Keep engine execution,
independent gameplay assertions and actual device results separate.
