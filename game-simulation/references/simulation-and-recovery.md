# Simulation, input and recovery

## Time authority

State which clock advances the game. A fixed-step loop accumulates eligible elapsed
time, advances bounded steps and handles excess backlog by an explicit policy. A
variable-step or turn-based design may be appropriate; preserve the accepted design
rather than mechanically installing a 60 Hz loop. Presentation pauses, menus and
interruptions need an explicit relationship to simulation time.

Separate simulation from rendering and cosmetic effects. A renderer may interpolate
between states; it must not apply authoritative damage or duplicate world updates.
Record RNG state, iteration ordering, floating-point envelope and platform/build
identity before claiming determinism. A fixed step alone is insufficient.

## Input and collision

Aggregate devices without letting one source's release erase another source's held
control. Separate edge actions from held state. A catch-up frame consumes a queued
edge once; subsequent steps use the appropriate held controls. Define ordering,
buffering, late inputs, input loss and neutral-state requirements after interruption.

Use one authoritative collision/position model per affected object. Declare units,
axes, anchors and collision shapes independently from sprite geometry. Test relevant
high-speed motion with a swept/continuous method or the accepted equivalent; endpoint
checks can miss a thin obstacle. Preserve deterministic tie-breaking for simultaneous
hits when the game requires it.

## Checkpoints and rewards

List snapshot fields, including RNG, entity-ID generation, supplies, enemies, pickups,
score, timers and progression. Separate session checkpoints from durable saves.
Discard/rebuild transient projectiles, pending input and presentation effects according
to the contract. Version persisted schemas and preserve prior user saves during changes.

A replayable local score can reset deliberately; a durable achievement/payment cannot
be issued twice merely because a checkpoint is replayed. Define the idempotency key
and persistence boundary for durable effects. Avoid asserting exactly-once behavior
from an in-memory flag. Rebuild stale renderer identities after rewinding entity IDs.

## Recorded replay checker

```sh
python3 scripts/check_replay_traces.py tests/fixtures/manifest.json
python3 -I -m unittest discover -s tests -p test_evidence.py -v
```

Manifest v1 binds a hashed input recording and at least two hashed replay traces to
build, seed and simulation rate. The input file specifies accepted edge IDs and step
indices. Each trace records a unique run ID, its render-cadence description, the input
hash, matching environment identity and consecutive global steps starting at zero.
Each step has canonical JSON state, consumed input edges and durable reward keys.
The independent accepted final state and durable reward set live in the contract.

The checker compares exact canonical state sequences, requires each input edge at
its accepted step exactly once, enforces declared durable effects, and checks the
independent final expectation. A checkpoint may rewind world time inside state; the
trace's global execution step remains monotonic. Do not use durable-reward checks for
ordinary rewards that the accepted game intentionally replays. Floating-point-tolerant
or sparse traces need a separately justified comparator; do not alter recorded values
to force this exact checker to pass.

This is recorded-evidence validation, not an engine or a simulator. Matching forged
or identically wrong intermediate states can still pass; maintain independent gameplay
oracles and actual engine execution. The final expectation catches matching wrong
end states. Python standard library only; 1 MiB per JSON artifact, bounded arrays,
32 runs maximum. Exit 0 is scoped pass, 1 invalid/inconsistent evidence, 2 unavailable
inputs/version or symlink paths. No device performance, physics or comfort is inferred.
