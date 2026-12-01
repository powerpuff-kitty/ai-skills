---
name: refactoring
description: "Restructure existing code while preserving accepted behavior and caller compatibility. Use for extracting or consolidating abstractions, moving responsibilities, simplifying control flow, replacing internal implementations, or deciding whether similar code should be reused. Excludes behavior-changing features, formatting-only cleanup, unresolved architecture redesign, and UI provider selection."
---
# Refactoring

## Objective

Improve a concrete structural problem without silently changing the contract that
callers observe. Judge improvement by the stated maintenance goal, preserved
behavior and relevant checks; line count or green tests alone is insufficient.

## Inputs and context

Establish the target source, desired improvement, accepted project instructions,
revision and existing local edits. Read affected callers, tests and native build
configuration. Use the project's designated authority; no Harness layout, tool,
framework or sibling skill is required.

Honor authorization already supplied by the request and project rules. An
implementation request permits its necessary scoped work; a review-only request
does not. Ask only about a consequential unresolved contract, conflicting edits,
or an action outside existing authority. Preserve user-owned work.

Read the [method and reuse examples](references/method-and-reuse.md) when contracts,
abstraction choice or caller migration need explanation. Use the
[record template](assets/refactoring-record.md) for consequential changes; keep
small changes proportionate. For shared packages, renderer bundles or generated
consumers, use [cross-repository contracts](references/cross-repository-contracts.md).

## Procedure

1. Define the structural goal, affected boundary and completion condition. For
   multi-step work, choose a bounded sequence and stop/reassessment condition
   appropriate to the task. Avoid open-ended rewriting or unrelated cleanup.
2. Inventory observable contracts: inputs, return shape/type, ordering, identity
   and mutation, errors, side effects, async/lifetime behavior, and relevant
   performance limits. Trace direct and indirect callers. Distinguish accepted
   behavior from a suspected existing defect; changing the latter needs its own
   explicit scope.
3. Run relevant existing checks and capture baseline outcomes. Preserve known
   failures and environment limits. Add focused characterization where callers
   depend on uncovered behavior; ensure a plausible broken transformation fails
   the check. A test that converts an iterator to a list cannot establish the
   caller's required return type.
4. Choose among extending an existing abstraction, extracting a shared contract,
   composing smaller operations, or retaining separate implementations. Compare
   semantics, ownership and change reasons, not textual resemblance. Avoid
   speculative configuration, dependencies and premature public APIs.
5. Apply one coherent transformation. Preserve public signatures and error/side
   effect semantics unless a migration is authorized. If changing a public
   boundary is in scope, identify consumers and use the accepted compatibility
   and deprecation strategy before removing old entrypoints.
6. Re-run the discriminating checks and relevant caller/build checks after each
   meaningful increment. Compare against the same baseline; do not weaken
   assertions, rewrite expected behavior or refresh baselines to conceal a
   regression. Retain the change only when its goal and contracts hold.
7. If a candidate fails, inspect the counterexample and correct the cause or
   undo only that candidate's edits. Never reset a shared/dirty worktree to erase
   unrelated work. Reassess repeated failures; stop when scope is complete or a
   required contract/check is genuinely blocked, reporting the exact gap.

## Output and completion

Report the structural goal, source identity, protected contracts/callers,
reuse decision and alternatives, changed boundaries, baseline versus final
checks, remaining failures and rollback approach. For executed checks retain
commands, environment, outcomes and relevant artifacts. Distinguish `pass`,
`fail`, `blocked` and `not_run`; proposed checks are not observations.

Complete when the scoped structural improvement is reviewable and supported by
behavior and caller evidence. State any unverified boundary instead of declaring
the entire application unchanged or correct.
