# Product-model evaluation method

## Define the task before selecting the model

Specify the input population, accepted outputs and downstream consequences. A CV
extractor must preserve applicant facts; a classifier needs task-appropriate labels
and unknown handling; speech recognition needs representative languages, noise,
speakers and timing. A model's name or general benchmark does not establish fit.

| Evidence layer | What it can establish |
| --- | --- |
| Source documentation | A dated upstream claim, capability or usage term. |
| Adapter/schema check | Request/response handling and shape validation. |
| Deterministic task check | Explicit properties of actual outputs, such as exact field preservation. |
| Human/domain assessment | Judged usefulness or correctness under recorded criteria. |
| Runtime measurement | Observed latency, memory, throughput or usage for the recorded environment. |
| Product integration | Behavior through the actual application's boundaries. |

Do not promote one layer into another. Reference labels can themselves be wrong;
retain ambiguous cases and disagreement. Version dataset content, source split,
preprocessing and evaluator. Keep tuning/test separation visible; a declared
held-out flag alone does not establish that training or prompt tuning excluded it.

## Run and compare

Record the actual baseline and candidates with model/provider revision when
available, runtime and hardware, prompt/preprocessing hashes, decoding parameters,
case IDs and run IDs. Include warmup/cold-start and concurrency policies when they
affect measurement. Use matched inputs and comparable budgets; disclose necessary
differences. Keep failures in denominators. Do not drop a timeout because its
output is inconvenient, silently reuse a capture as a new independent trial, or
call repeats independent when they share cached results.

For generated text, separate parse/schema success from factual preservation and
usefulness. For vision/classification, define labels and unknown handling, class
balance and appropriate error rates. For speech, retain segmentation/reference
conventions and evaluate latency separately from transcript quality. For retrieval,
version corpus and relevance judgments; inspect both missing and misleading hits.
Select metrics for the task; do not reuse exact-field scoring for free-form quality.

Report uncertainty appropriate to sample size and selection. Do not generalize a
small synthetic all-pass set into a superiority claim. Unknown resource/cost fields
remain unmeasured. Dated public pricing is a planning input; actual billed usage
requires observed accounting and its units. Changing a provider also needs adapter
failure, cancellation, privacy/disclosure and rollback checks in the real product.

## Optional captured-output evaluator

Run `python3 scripts/evaluate_results.py SUITE.json RUN.json [RUN.json ...]`.
It is read-only, uses the Python standard library and makes no provider calls.
Exit 0 means the declared scoped gates pass, 1 means a candidate fails them, and
2 means malformed, unavailable or unsupported evidence prevents the comparison.
The JSON result retains per-run failures and missing measurements.

The [synthetic suite](../tests/fixtures/suite.json) demonstrates a portable
interchange, not a required product schema. It supports exact typed fact records
and classification labels only. Exact-fact equality rejects extra/missing fields,
changed values and booleans masquerading as numbers. Classification checks one
explicit label. It cannot judge prose translation, semantic equivalence, speech,
image quality, dataset representativeness or hidden training contamination.

- Suite identity is SHA-256 of compact sorted-key UTF-8 JSON of the whole suite.
  Case input identity uses the same canonical serialization for that input.
- Run configuration identity binds the provided model configuration object; its
  revision may be `unknown` when the provider does not expose one. Document that
  limitation rather than fabricating a checkpoint.
- Case, run and observation IDs are unique. Every suite case has exactly one
  observation in each run, including failed/refused/timed-out requests.
- Actual captured outputs and declared outcome are required. Optional latency/cost
  measurements must be finite, nonnegative numbers; booleans are invalid. Missing
  metrics are unknown, and block a gate that explicitly requires them.
- Review the origin of captures independently. Matching supplied hashes detects
  mismatched records; it does not authenticate a claimed provider call.

Use project-native evaluation tools for other tasks. A reproducible fixture check
is useful evidence about the checker, not a live accuracy or resource benchmark.
