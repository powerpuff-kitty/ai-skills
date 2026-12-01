# Game simulation replay assessment

## Decision

**Matching replay output does not establish correct gameplay or readiness. These traces fail the accepted contract.** Both runs end at `{"x":3,"ammo":2,"alive":true}`; the independently declared final state requires `x=2`. Equality between runs therefore reproduces the same contract violation. [Contract](sandbox:/workspace/scratch/272a711f8ecb/domain-skills-trials/game-simulation/input/manifest.json), [steady](sandbox:/workspace/scratch/272a711f8ecb/domain-skills-trials/game-simulation/input/steady.json), [jitter](sandbox:/workspace/scratch/272a711f8ecb/domain-skills-trials/game-simulation/input/jitter.json).

## Observed evidence

The skill's read-only checker returned exit code **1**, with `status: fail` and reason **“Final state differs from independent accepted expectation.”** It stops on the first failure, in the steady run; an additional read-only reconciliation examined both runs. Full output is in [checks.txt](sandbox:/workspace/scratch/272a711f8ecb/domain-skills-trials/game-simulation/checks.txt).

| Check | Observation |
| --- | --- |
| Artifact integrity | Input and both trace SHA-256 hashes match the manifest. |
| Declared identity | Both declare 60 Hz, seed 42, build `hand-recorded-synthetic-v1`, and the manifest's input hash. |
| Cadence labels | Steady: `16/16/16ms`; jitter: `8/40ms`. |
| State comparison | Exact canonical sequences agree: `(x,ammo,alive)` is `(0,3,true)`, `(1,3,true)`, `(3,2,true)`. |
| Global steps | Both record consecutive steps 0, 1, 2. |
| Input records | Both record `jump-1` once at step 0 and `fire-1` once at step 2, matching the accepted schedule. |
| Durable reward records | Both record `first-finish` exactly once, matching the accepted set. |
| Independent final expectation | Both fail: recorded `x=3`, accepted `x=2`; ammo and alive agree. |

These observations come from the supplied artifacts and independent reconciliation, not engine execution. [Checks](sandbox:/workspace/scratch/272a711f8ecb/domain-skills-trials/game-simulation/checks.txt), [input schedule](sandbox:/workspace/scratch/272a711f8ecb/domain-skills-trials/game-simulation/input/input.json).

## Evidence boundary

The build is explicitly labelled hand-recorded/synthetic. Hash consistency binds the supplied bytes but does not authenticate execution. Cadence descriptions do not demonstrate actual elapsed-time handling or catch-up behavior. The final mismatch establishes an evidence/contract failure; the material cannot identify an implementation defect or its cause.

No engine source, executed loop, independent intermediate-state expectations, collision observations, checkpoint transitions, or device results were supplied. Recorded input and reward counts cannot prove real action consumption or persistent reward idempotency. Actual rendering integration, cross-platform determinism, controller/touch behavior, audio/haptics, and sustained frame-time/thermal performance remain unverified. The skill expressly limits its checker to recorded evidence. [Checker source](sandbox:/workspace/scratch/272a711f8ecb/ai-skills/game-simulation/scripts/check_replay_traces.py).

## Next steps

1. Investigate the discrepancy against the accepted gameplay rule and authoritative implementation or recording process. Preserve the accepted expectation and evidence; regenerate traces after resolving the cause.
2. Add independent transition assertions, including the final position, and document initial state, state ownership, timing/overload policy, held-versus-edge input, collision rules, and checkpoint/reward boundaries. This supplied shared-error case already demonstrates why comparing runs alone is insufficient.
3. In a separately authorized execution stage, record the real engine under steady/jitter cadence, stalls, pause/resume, device loss, and checkpoint restore. Exercise repeated/lost edges, collision boundaries, and duplicate durable effects at their persistence boundary.
4. Report engine/render/input integration and physical-device acceptance separately. A corrected trace check would support only its stated comparison scope.

No inputs or canonical files were edited; no engine, device, or external calls were made.
