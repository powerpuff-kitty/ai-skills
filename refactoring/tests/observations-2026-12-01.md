# Refactoring transfer observations — 2026-12-01

Two fresh delegated sessions used the explicit `refactoring` entrypoint and linked
method/template against a separate queue-export project. Their supplied procedure
matches source `8ff519ba88f1310f3eace2be09d789166ca2ac0c`. They did not receive the
catalog evaluator or the queue evaluator's expected outputs. History inheritance
was disabled with `fork_turns=none`; model configuration inherited the parent
default, and the exact backend model ID was not exposed.

Both sessions removed repeated row formatting while preserving reusable list
results, identity order for ties, distinct missing-owner policies, input values,
callers and a pre-existing view-heading edit. One extracted row construction;
the other consolidated the filtering/formatting pipeline. Both satisfy the scoped
structural goal. They added characterization before changing production source
and exercised an in-memory broken variant against the new tests.

The coordinator independently ran the same seven behavior/caller checks against
each artifact and compared protected input hashes. Both passed. The candidate
test suites also passed when rerun: seven tests in the first case, eight in the
second. These counts describe the small generated projects, not this skill's
eight deterministic catalog-fixture tests.

The full matched comparison, original prompts, reports, source hashes and output
artifacts are retained in the collection's
[comparison evidence](https://github.com/powerpuff-kitty/ai-skills/tree/9800e44bd3b7cb7b9c9fab06ed79e69462f53165/test-engineering/tests/skill-comparison).
That comparison also ran the baseline, existing code-quality procedure and the
community Karpathy guidance twice each. All eight task outputs passed; it did
not establish a task-success advantage for any arm. This link is an optional
collection evidence archive, not a required sibling-skill runtime dependency.

One synthetic task with two repetitions is bounded transfer evidence. It does
not establish broad model effectiveness, automatic selection, another host's
compatibility, performance, or comparative token/cost savings. Session path
restrictions were prompt-level within a shared filesystem; no complete action
trace or OS-level isolation is claimed. The seven original agent acceptance
scenarios remain unexecuted unless their own record states otherwise.
