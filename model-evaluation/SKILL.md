---
name: model-evaluation
description: "Qualify application AI models or provider changes with representative task data, pinned configurations, quality and failure criteria, resource measurements and reproducible comparisons. Use for product text, speech, vision, classification or retrieval model evaluation. Excludes coding-agent registry selection, generic API wiring, model training and unmeasured model leaderboards."
---
# Model Evaluation

## Objective and inputs

Determine whether a candidate model can support the accepted product task and its
constraints. Establish task/consumer behavior, baseline and candidates, data and
privacy scope, quality gates, available runtime/hardware, and time/cost limits.
Carry forward existing authorization; use synthetic or already authorized local
inputs when live disclosure or paid calls are outside the accepted scope.

## Context

Inspect product contracts, current adapters, failure behavior, evaluation data,
model/runtime identities and actual source/weight terms. Keep unknown claims
unknown. This procedure needs no model account, registry, Harness layout or
sibling skill. Use [the evaluation method](references/method.md),
[worked examples](references/worked-examples.md) and the
[evaluation record](assets/evaluation-record.md).

## Procedure

1. Define the decision and observable acceptance criteria before inspecting final
   candidate outputs. Separate transport/schema validity, task correctness,
   operational failure handling, resource limits and user-facing suitability.
   Retain a baseline, relevant slices and an insufficient-evidence outcome.
2. Build representative, versioned cases and reference judgments. Record selection,
   exclusions, ambiguity, source rights and privacy constraints. Keep evaluation
   cases separate from tuning examples; record suspected leakage. Use appropriate
   domain metrics and human assessment rather than one universal accuracy score.
3. Pin model/provider revision where exposed, runtime, hardware, quantization,
   preprocessing, prompt/configuration, decoding and evaluator identity. Record
   hidden provider revisions as unknown. Compare matched inputs and budgets;
   disclose any incompatible settings rather than presenting unmatched runs as
   a controlled comparison.
4. Run only authorized workloads. Capture case/run IDs, exact input identity,
   bounded raw outputs, failures and measured usage/timing. Preserve refusal,
   incomplete/malformed output, timeout, cancellation and unavailable outcomes.
   Stop at the agreed budget; do not silently retry until a favorable sample appears.
5. Score actual outputs against the task contract. Check factual preservation,
   supported uncertainty and relevant subgroup failures in addition to schema.
   Keep structured deterministic checks separate from judged quality; retain
   review criteria and disagreement. Unknown latency, RAM or cost stays unknown,
   never zero. Measure real integration boundaries where they matter.
6. Compare scoped results and uncertainty. Investigate regressions and cost/resource
   tradeoffs; use a held-out recheck after tuning. The optional
   [capture evaluator](scripts/evaluate_results.py) verifies identities and scores
   bounded exact-fact/classification fixtures, not arbitrary prose, speech or vision
   quality. A passing synthetic capture does not qualify a live provider.
7. Implement only the authorized integration change, if part of the task. Preserve
   validation, cancellation, disclosure, fallback and rollback behavior. Verify
   actual adapter/runtime behavior separately from offline quality evidence.
   Deliver the decision, reproducible artifacts, failed cases and unresolved gates.

## Output and completion

Return candidate/baseline identities, dataset/evaluator provenance, per-case and
aggregate results, actual resource observations, integration evidence and a scoped
accept/reject/insufficient-evidence decision. Distinguish supplied captures,
executed model calls, structural checks, judged quality and deployment. Complete
when the requested evaluation or integration is reviewable and limitations remain
visible. [Acceptance cases](tests/cases.json) remain unexecuted specifications
unless a corresponding task observation is recorded.
