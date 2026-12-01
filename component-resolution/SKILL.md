---
name: component-resolution
description: "Resolve an implementation component need against approved project primitives, internal registries, and compatible external UI component providers, then produce a safe adaptation/import plan. Use when the user asks which component/library to use, wants to reuse Spectrum/shadcn-style source, or needs to avoid inventing a duplicate primitive. Do not use to define the visual identity, browse inspiration without implementation intent, or silently install incompatible provider code."
---
# Component Resolution

## Objective

Select or adapt a reusable implementation primitive for a concrete need while preserving project identity, behavior, stack constraints and source provenance.

## Inputs

Required: component need and target project stack. Optional: approved Design Genome/component inventory, internal registry, external provider artifacts/MCP access, dependency policy, license constraints, and required states/behaviors.

## Context

Read the target's instructions and designated design/component authority, such as accepted docs/ADRs and token/component source; use `.agentic/DESIGN.md` only where that contract exists. If authority is unclear, record the gap and keep recommendations provisional. Apply the [shared rules](references/design-intelligence.md). Use the [worked resolution](references/worked-resolution.md) for candidate discovery and adaptation, and the [resolution record](assets/resolution-record-template.md) for a reviewable decision. For packaged renderers or generated dictionaries/assets, use [generated-resource reuse](references/generated-resources.md) to preserve source pins, build identity and actual consumer behavior. Project-owned approved components take precedence over external providers.

## Procedure

1. Define capability, states, accessibility behavior, public API and caller constraints without assuming a library. Establish existing task authorization; an implementation request can already authorize a bounded adaptation.
2. Search actual component sources, exports, stories, registries and callers. Record paths and revisions; do not infer availability from a name or screenshot. Resolve in order: **approved project component → approved internal registry → compatible external provider → unresolved gap**.
3. For each candidate, inspect framework/runtime/language/styling/primitives/motion/dependency compatibility and license/source/version provenance.
4. Classify candidate use as **directly compatible**, **adaptation candidate**, **reference-only**, or **incompatible**. Example: React-only source is not a direct install for a Vue target, though its interaction behavior may be useful reference evidence.
5. Never fabricate an API from a screenshot or provider name. If exact source/metadata is unavailable, report the gap.
6. Choose reuse unchanged, extend the existing contract, compose existing primitives, or create a bounded new primitive. Similar appearance alone does not establish interchangeable semantics; keep separate contracts where callers differ. For adaptation, map token/style, motion, accessibility, API, dependency and provenance changes before editing.
7. Perform imports/changes already authorized by the task and project policy; ask only for a material unresolved scope, rights or authority decision. Preserve required license notices and source/version identity. Provider defaults must not become accepted identity or global tokens automatically.
8. Establish a baseline, adapt in a bounded step, then verify required states and existing callers. Record actual checks and unavailable coverage; reject or revise a candidate that breaks the contract, preserving unrelated owner edits. Treat the adopted project copy as the implementation authority; future upstream refresh is a separate scoped change.

## Output

Return searched sources, candidate comparison, compatibility reasons, selected reuse/adaptation mode, provenance/license, change/caller impact, remaining decisions and implementation-brief inputs. For implementation, record baseline/candidate identity, checks/results and acceptance/rollback; mark untested interaction or assistive behavior explicitly.

## Completion

Existing project primitives were preferred, compatibility is explainable rather than guessed, incompatible source was not installed, external defaults did not redefine identity, license/provenance is retained, and any import/update action remains explicit and reviewable.
