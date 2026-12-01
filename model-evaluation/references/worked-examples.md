# Worked product-model evaluations

## Structured applicant facts

A fictional application extracts a person's name, experience and skills from an
authorized CV. Establish a reference record from the supplied source and include
ambiguous/missing fields. Keep source facts separate from generated suggestions.

A candidate returns valid JSON but changes five years of experience into seven.
The adapter succeeds, while the task check fails. Preserve that failed output and
inspect whether the prompt, preprocessing or model caused it. Recheck on held-out
cases after correction rather than merely rerunning the failed example until it
passes. Include refusal, incomplete response, timeout and cancellation at the
actual adapter boundary. Preserve the existing fallback and disclosure behavior.

The bundled [capture fixture](../tests/fixtures/baseline.json) is authored synthetic
data; it is not evidence that any model or provider was invoked. Its evaluator
checks exact typed fields and identities only. Real candidate usefulness and
language quality need task-specific judgments and representative cases.

## Local acoustic classifier

A desktop caption application considers a local sound classifier. Record model
and weight provenance, preprocessing window/sample rate, label taxonomy and
whether the runtime fits the target device. Separate classification quality from
caption latency and device capture behavior.

Select representative held-out recordings under the accepted data scope, including
quiet, overlapping sound, unfamiliar events and multiple devices. Keep uncertain
reference labels and class imbalance visible. Measure quality and resource use
through the actual selected runtime; a catalogue's sourced RAM claim is not a local
measurement. Missing hardware prevents a hardware qualification claim but does not
prevent useful offline evaluation design or artifact checks. Evaluate cancellation
and late-result handling before attaching detections to a live user interface.

## Provenance and limits

- [CV Generator migration at 2576113](https://github.com/powerpuff-kitty/cv-generator/blob/2576113dce5a0a5ddb038b4b0ea2cfc89a5e86f9/docs/reports/2026-11-17-openai-migration.md)
  distinguishes structured response behavior, fact preservation, failures and
  synthetic live functionality from broad salary/translation quality.
- [AI Catalogue at cd8ea63](https://github.com/powerpuff-kitty/ai-catalogue/blob/cd8ea63ec21906e3c8c593d3b0c2cb4ec99688e8/README.md)
  distinguishes sourced, reproduced and measured model evidence and unknowns.

These are method provenance, not runtime dependencies or fresh benchmark claims.
For current model APIs, checkpoints, terms and prices, inspect the relevant primary
provider/runtime documentation during the actual task.
