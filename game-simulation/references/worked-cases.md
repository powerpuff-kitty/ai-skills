# Worked game cases

These are synthetic transfer cases. The tiny recorded traces are hand-authored;
they are not outputs of a newly implemented game engine.

## Case A: an action game after a stalled frame

The accepted loop advances at fixed simulation steps. A jump press arrives before a
render stall, then three catch-up steps run. Consume the press once, retain the held
control as appropriate and bound total catch-up work. When an interruption pauses the
mission, prevent buffered/held fire from producing an unwanted shot on resume. A
checkpoint retry restores state and resets presentation generation so old projectiles
and effects cannot reappear under reused entity IDs.

Replay the same input schedule under steady and jittered rendering. Observe the actual
engine and compare authoritative state, not screenshots alone. Test a deliberately
broken implementation that repeats input edges on catch-up; the same number of rendered
frames is not an adequate assertion. Physical-device touch comfort remains separate.

## Case B: strategy turns with a durable unlock

A strategy game advances on accepted turn commands, not wall-clock render frames.
Record stable command IDs, deterministic ordering and RNG state. A checkpoint restores
world state, while an account-level unlock uses its own durable idempotency key. A
retry may recompute local simulation, but must not award the same durable unlock twice.
Use transaction/recovery tests at the actual persistence boundary when that behavior
is in scope. The recorded-trace checker can reject duplicate keys; it cannot prove the
storage transaction or network delivery implementation.

The fixture includes an independent expected final state. Making both replay files
contain the same wrong final ammo count still fails; comparing runs only to each other
would miss it. It also distinguishes a boolean state value from a numeric one, preserves
input hashes, and rejects lost actions and reordered global steps.

## Source provenance

[Metal Slug iOS timing/input/checkpoint architecture](https://github.com/powerpuff-kitty/metal-slug-ios/blob/23389b7e94277028ef16a0cd25c9a86db7bb8204/docs/ARCHITECTURE.md)
provides the action-game pattern. Its frame rate, coordinate choices and in-memory
checkpoint scope are project-specific. The strategy/durable-unlock case is a synthetic
transfer; it does not claim that the source game implements durable account rewards.
