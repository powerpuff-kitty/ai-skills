---
name: code-quality
description: "Inspect and improve repository formatting, linting, type-safety, complexity, duplication, dead-code and convention drift from deterministic tool/config evidence. Use when the request is specifically about code readability/maintainability quality gates or fixing their findings. Do not use for broad repository health audits, architecture-only reviews, security reviews, performance profiling, or a behavior-preserving structural refactor without quality findings."
---
# Code Quality

## Objective

Assess and improve code readability, consistency and maintainability using the target project's accepted quality contract, native tool configuration and reproducible source evidence. Preserve the distinction between configuration discovery, static analysis and checks that were actually executed.

## Inputs

Required: target repository and the requested quality scope. Optional: changed revision/range, accepted project quality contract, baseline artifact, lint/format/typecheck output, CI evidence, and authorization to execute checks or apply fixes.

## Context

Start with the target's `AGENTS.md` and project-selected architecture/quality context. Use the [review guide](references/review-guide.md) for TypeScript, Rust, partial-support, baseline and autofix decision examples. Detect the languages and existing formatter/linter/typechecker configuration before proposing tooling. When an installed compatible `ah` exists, `ah quality detect` and `ah quality analyze` may provide read-only evidence. Load language/tool guidance only for ecosystems present in scope.

Project-native conventions outrank generic preferences. Tool presence does not prove execution, and a missing tool does not authorize installing it. Keep architecture dependency rules separate from quality rules while reusing accepted architecture evidence when import/dependency hygiene is in scope. Use the project's available rule/diagnostic identifiers; Harness tooling and IDs are optional.

Resolve authorization from the user's request, prior decisions and project rules once. Continue ordinary checks and scoped fixes already authorized by that context; ask only about a consequential unresolved decision, conflict or action outside that scope. A skill supplies no extra permissions.

## Procedure

1. Establish the reviewed revision/range, languages, generated/vendor exclusions, accepted quality authority and whether execution or writes are authorized.
2. Detect existing formatters, linters, typecheckers, package/workspace scripts, EditorConfig and language-specific configuration. Record discovered commands with `executed: false` until they actually run.
3. Inspect deterministic static evidence first: explicit compiler/type-safety posture, suppressed diagnostics, formatting/lint configuration, import hygiene and project-selected thresholds. Unsupported parser/config semantics remain `not_checked`.
4. For complexity, duplication, dead-code, naming and documentation findings, require a reproducible analyzer/tool result or an accepted project rule plus exact source evidence. Do not turn personal style preferences into violations.
5. Execute project-native checks within the established authorization. Record command, working directory, tool/version, exit status and scope. Do not silently substitute another formatter/linter or add an unapproved dependency.
6. Prioritize fixes by correctness and architectural risk before cosmetic churn. Prefer the smallest change that removes the finding while preserving behavior and accepted conventions.
7. Apply autofix only when authorized and bounded to the requested scope. Review the resulting diff; a formatter's ability to rewrite code is not approval to rewrite unrelated files.
8. For legacy debt, preserve the current finding inventory. If a project baseline/ratchet exists, prevent new/increased findings without describing historical debt as clean. Never regenerate a baseline merely to make a regression disappear.
9. Re-run the same relevant checks after a fix. Compare the baseline and candidate before accepting the change; preserve unrelated edits when undoing an unsuccessful candidate. Stop after the requested finding is resolved, or report a concrete blocker when the agreed budget or available evidence is exhausted. Report remaining failures, blocked checks and unsupported coverage separately.

## Output

Return repository/revision identity, detected languages and quality tooling, accepted authorities, performed and unperformed checks, and findings with native diagnostic code and an accepted project rule ID when available. Include a Harness rule ID only when that project uses one; otherwise retain a descriptive finding label without inventing an ID. For each finding include category, severity, exact evidence, enforceability/confidence, smallest remediation and verification needed.

When implementation was requested, summarize changed files and the exact validation that ran. Keep `pass`, `blocked`, `not_checked` and `unsupported` distinct. Do not manufacture a blended quality score when the deterministic measurements do not support one.

## Completion

The result makes clear what was detected versus executed, does not replace project conventions with generic preferences, and does not claim unmeasured quality. Any applied fix is bounded, reviewed against the requested scope and followed by the strongest authorized verification available. Legacy baselines remain visible and cannot be refreshed to hide newly introduced debt.
