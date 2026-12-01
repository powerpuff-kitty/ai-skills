---
name: game-simulation
description: "Implement or review authoritative gameplay simulation, timing, input, collisions, checkpoints and replay with reproducible behavior. Use for game-loop correctness, fixed-step/catch-up bugs, action consumption and state restoration. Do not use for asset-only preparation, ordinary app lifecycle or claims of device performance from headless tests."
---
# Game Simulation

## Objective and inputs

Deliver the accepted gameplay behavior across supported frame cadence, input and
session transitions. Establish the project/engine, world rules, timing policy,
input devices, RNG/seed, state ownership, collision model, checkpoint/replay contract,
target devices and authorized changes.

## Context

Read the project's gameplay contract, real loop, input routing, world state and
rendering boundaries. Use [simulation and recovery](references/simulation-and-recovery.md)
for timing/input/checkpoint decisions and [worked cases](references/worked-cases.md)
for an action game and a turn/tick-based strategy transfer. No particular engine,
Harness layout, mobile platform or sibling skill is required.

## Procedure

1. **Establish observable rules and a baseline.** Record build, configuration, seed,
   accepted input schedule, starting state and current failures. Trace real callers
   and preserve user edits. Carry forward authorization already granted; distinguish
   gameplay changes from presentation-only changes and unrequested content expansion.
2. **Assign authority.** Name the owner of simulation state, timing, collision, RNG,
   input aggregation, persistence and presentation. Avoid competing physics/position
   writers. Keep effects and UI updates from secretly determining damage or rewards.
3. **Define timing and input semantics.** Choose the required fixed/variable/turn model,
   elapsed-time source, catch-up limit and overload policy. Separate held input from
   edge events, and consume each accepted edge once. Define ordering, buffering,
   simultaneous devices, pause/resume and device-loss behavior explicitly.
4. **Implement the bounded change.** Reuse existing state and collision architecture.
   Specify coordinate conventions, entity identity and relevant swept/intersection
   behavior. Keep simulation determinism within its actual platform/math envelope;
   a fixed step alone does not guarantee bit-identical replay across machines.
5. **Make restoration complete.** Define exactly what snapshots retain or discard:
   RNG state, counters, supplies, IDs, enemies, rewards, timers and transient effects.
   Version persisted schemas. Rebuild stale presentation state after restore; clear or
   suppress buffered/held actions according to the contract. Prevent repeated durable
   rewards without forbidding intentional replayable gameplay rewards.
6. **Verify behavior at the right boundary.** Replay accepted input across multiple
   render cadences, stalls and interruptions. Check collisions, action counts, reward
   identity, checkpoint restoration and lifecycle calls against independent expectations.
   The optional [replay checker](scripts/check_replay_traces.py) compares bounded recorded
   state traces and event consumption; it does not run an engine or prove physics,
   fairness, input comfort or device frame rate. Exercise a plausible broken variant.
7. **Deliver and qualify.** Provide implementation/source, reproducible inputs and the
   [simulation record](assets/simulation-record.md). Report headless, engine, rendered,
   controller/touch, audio/haptics and sustained device results separately. Missing
   engine/hardware evidence remains unverified rather than inferred from unit checks.

## Output and completion

The requested gameplay contract is implemented or reviewed with traceable timing,
input, collision and recovery decisions. Replays preserve the declared invariants
under tested conditions, and remaining platform or device gaps are explicit. The
[acceptance cases](tests/cases.json) are specifications until separately observed.
