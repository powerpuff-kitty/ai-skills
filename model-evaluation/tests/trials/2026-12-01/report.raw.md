# Candidate evaluation

## Decision

**Insufficient evidence for product adoption; do not adopt on this record.** The supplied run is incomplete and contains a confirmed task failure. It is also explicitly a manually authored synthetic capture, so even a complete passing fixture would not establish real model quality or deployment readiness. [Sources: suite](input/suite.json), [run](input/baseline.json), [checks](checks.txt).

## Scope, criteria, and provenance

Before inspecting candidate outputs, acceptance was fixed to the suite's declared requirement: **all four cases must pass** exact typed fact/classification or expected-outcome checks. Product adoption additionally requires representative quality, failure handling, resource, and integration evidence. The suite supplies no resource limits or broader product contract.

Dataset: `synthetic-product-evaluation-v1`; declared split: `authored-fixture-not-a-real-held-out-dataset`; evaluator: `exact-facts-and-label-v1`. The run is `synthetic-candidate-trial`, provider `synthetic`, model `authored-fixture`, revision `fixture-v1`, runtime `no inference runtime invoked`. Despite its filename, `baseline.json` supplies this candidate only; there is no separate baseline for comparison. [Suite](input/suite.json); [run](input/baseline.json).

The assigned read-only evaluator ran locally under Python 3.12.14 and exited **2**, returning `unavailable`: “missing observations; failures must remain in the denominator.” A supplemental inventory used its typed-equality function without changing inputs. Suite, configuration, and both supplied input hashes match; evaluator source hash and complete command are recorded in [checks.txt](checks.txt). Matching hashes establish consistency, not provider-call authenticity. No model calls were executed.

## Observed quality and missing outcomes

| Suite case | Evidence | Assessment |
| --- | --- | --- |
| `facts-known` | Declared success; `years: true` instead of integer `5`; name and skills match | **Fail:** wrong type and lost fact, irrespective of valid JSON or declared success |
| `facts-unknown` | Name matches; `years: null`, `skills: []` | **Pass:** exact reference match preserves supplied uncertainty |
| `label` | No observation | **Unknown:** expected successful label `alert` is unverified |
| `unsupported-input` | No observation | **Unknown:** expected refusal is unverified |

There are **one observed pass, one observed failure, and two missing observations across four required cases**. The complete-run pass rate is unavailable; dropping missing cases would conceal evidence gaps. Nothing establishes whether omitted requests were attempted, timed out, cancelled, refused, or errored. These four authored fixtures cannot estimate population accuracy, subgroup performance, or superiority. There is no domain-review record or demonstrated held-out independence. [Evidence](checks.txt).

## Resource and integration evidence

Both supplied observations have `latency_ms: null` and `cost_usd: null`: **zero measured observations, not zero latency or cost**. Memory, hardware, throughput, token usage, billed usage, concurrency, and cold-start behavior are unmeasured. No actual adapter, cancellation, timeout, malformed-output, fallback, disclosure, or rollback behavior was exercised. The configuration supplies prompt/preprocessing hashes but not reproducible source contents, decoding settings, or a real inference environment. [Run](input/baseline.json).

## Concrete next step

Create a new, versioned qualification run while preserving these captures. First investigate the boolean substitution and recover or explicitly record every missing outcome; do not fabricate replacement successes. Establish the product contract, representative held-out cases, a matched baseline, and resource budgets. Then execute authorized workloads through the real candidate adapter, retaining every outcome and measuring latency, usage/cost, and target-device resources. Verify failure handling and fallback, and perform a held-out recheck after any correction. Reconsider adoption only against that complete evidence and predetermined gates.
