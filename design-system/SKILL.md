---
name: design-system
description: "Create or evolve the reusable UI system: tokens, semantic roles, component contracts, variants, states, layouts, patterns, accessibility expectations, and adoption rules. Use when the user asks to define or substantially extend shared interface primitives used across product surfaces. Do not use to discover the brand/art direction, research external UI references, select an external component provider, or merely audit conformance to an existing system."
---
# Design System

## Objective

Define a coherent reusable UI system that implements accepted identity/design intent through accessible tokens, components, states, layouts, and usage rules.

## Inputs

Required: product/UI scope and accepted design intent or desired reusable-system goals. Optional: project-designated approved Design Genome, Design Analysis evidence, current tokens/components, framework, accessibility target, supported themes/platforms, and accepted references.

## Context

Read the target's instructions and project-selected design authority: accepted design docs/ADRs, token/component sources, or `.agentic/DESIGN.md` when that contract is used. Without a designated authority, inventory the supplied sources and label proposed rules; do not require Harness files or invent approval. Apply the [shared rules](references/design-intelligence.md). Load the [worked system](references/worked-system.md) for semantic roles, state contracts and adoption; use the [system record](assets/system-record-template.md) when useful. Treat a Design Genome as authoritative only when the project designates that artifact/version. Resolve material conflicts rather than silently selecting the newest source.

## Procedure

1. Establish scope, design mode, accepted sources and existing authorization. Continue task-authorized implementation; ask only about unresolved consequential decisions or expansion beyond that scope. Inventory current tokens, components, patterns, states and repeated bypasses.
2. Map accepted identity intent into primitive and semantic tokens: typography, color, spacing, geometry, elevation, density, motion, icons, and theme roles. Preserve distinct roles even when current values match; retain theme/context and original units.
3. Define component APIs, anatomy, variants, states, responsive behavior, accessibility expectations, and source ownership.
4. Establish reusable layout/pattern guidance and composition boundaries without creating page-specific components unnecessarily.
5. Preserve design mode: `extend` work should not revise identity/system rules unless a genuine gap is identified and approved; `explore`/`revise` allows proposals, not automatic publication or approval.
6. Prefer existing approved project components. Route missing implementation primitives or external libraries through `component-resolution` rather than silently importing provider defaults.
7. Establish a representative baseline, implement a bounded change, and compare the required states and consumers. Use examples/stories/fixtures and meaningful checks; distinguish source/contrast assertions, rendered interactions, assistive-technology checks and subjective review. Do not equate any one of these with full accessibility conformance.
8. Define adoption, migration, deprecation, and exception rules. Identify affected consumers, compatibility aliases and removal criteria; verify a changed shared token propagates to intended consumers without changing unrelated semantic roles. Preserve owner changes and use a scoped rollback if a candidate fails.
9. Propose Design Genome/system updates explicitly; do not silently promote inferred rules or external reference styles into accepted truth.

## Output

Return token/component inventories, component/state contracts, layout/pattern rules, source ownership, migration/adoption plan, authority conflicts and unresolved decisions. For changes, record baseline/candidate identity, actual checks/results, acceptance decision, rollback and remaining coverage; distinguish proposed system/Genome updates from accepted truth.

## Completion

The reusable system implements accepted identity intent; required component states and accessibility expectations are covered; project primitives are preferred over external defaults; accepted evidence is traceable to rules; source-of-truth conflicts are visible; and any identity/system changes remain explicit, reviewable proposals rather than accidental drift.
