---
name: adapter-sync
description: "Synchronize vendor-required agent instruction files as thin adapters to root AGENTS.md and .agentic project truth. Use when creating, updating, checking, or reconciling Codex, Claude, Gemini, Copilot, or Cursor adapter files. Do not use for general documentation migration or for changing canonical project rules."
---
# Agent Adapter Synchronization

## Objective

Keep vendor-specific instruction surfaces minimal, non-authoritative, and consistent with the canonical project router.

## Inputs

Required: target repository. Optional: target vendors, existing adapter files, replacement authorization, and vendor-specific path constraints.

## Context

Read the target root `AGENTS.md`, its accepted routes and `.agentic/manifest.yaml` when present. Use the [adapter resource guide](references/native-adapters.md) for host assets and the [worked synchronization](references/worked-sync.md) for preservation and drift checks. The [shared typed-UI body](references/typed-ui-body.md) is the authoring source for this skill's two optional scoped assets; installed adapters remain self-contained. Do not copy product, architecture, security, policies, packs, or full skill bodies into adapters.

## Procedure

1. Detect supported vendor locations already present or explicitly requested; do not invent unsupported files.
2. Record the source revision or content hashes, existing adapters and configuration that must be preserved. Resolve action scope from the user request and project rules; carry existing authorization forward.
3. Compare adapter authority claims and routing with root `AGENTS.md` and its accepted context. Separate shared guidance from intentional host-specific activation metadata; matching bodies do not prove matching host behavior.
4. Generate the smallest vendor-compatible routing statement needed. Compare each shared body with its reviewed source, not only with other adapters: all copies can drift together.
5. Treat divergent substantive instructions or unclear ownership as concrete conflicts. Preserve the affected content and continue independent authorized work; ask only for a missing replacement decision, not approval already supplied.
6. Apply bounded changes, preserving unrelated settings and canonical files. Run the same synchronization again and compare bytes to establish idempotence; do not infer it from a single clean-looking output.
7. Check canonical references, unexpected instructions and preserved configuration. For the shipped Claude/Cursor profiles, optionally run [the read-only snapshot checker](scripts/check_adapter_sync.py) against before/after copies. A conflict requires inspection; unsupported custom syntax is not proof of a broken host. Other profiles and semantic conflicts require source review.

## Output

Report baseline and resulting identities, adapters created/updated/unchanged, preserved vendor configuration, actual commands/results, conflicts requiring review, and idempotence evidence. Distinguish package checks, snapshot byte checks, semantic review, and observed host loading/activation; leave unexecuted coverage explicit.

## Completion

Requested adapters route to accepted project truth without adding competing authority, unrelated settings are preserved, and a second synchronization produces no further changes. Unresolved conflicts remain visible and are not overwritten or reported as verified. Static checks do not certify host loading or instruction adherence.
