# Independent data and language package review

## Scope and conclusion

Reviewed the supplied immutable snapshot `b25015d82af98ccb1d11dc4da6821f9cac004f7f` at `/workspace/scratch/272a711f8ecb/domain-skills-review/source`, covering:

- `source-ingestion`
- `geospatial-processing`
- `localization-engineering`
- `document-translation`
- `model-evaluation`

The five skills are usable as standalone procedural packages. Their triggers, exclusions, local references, and separation of structural evidence from runtime/domain qualification are clear. I found one reproducible malformed-input defect shared by three helpers, plus a lower-practical-reach false-pass defect in the spatial helper's supported numeric domain. I found no material defect in `source-ingestion` within this review.

All 64 shipped unit tests passed independently on Python 3.12.14. These are helper checks, not agent-task trials or live-provider evidence. No canonical files were changed, and no provider, model, GIS, browser, or translation service was invoked.

## Findings

### DL-1 — P2: Three helpers crash on JSON arrays in enum fields instead of returning unavailable

**Affected locations**

| Package | Failing operation | Incomplete CLI exception boundary |
| --- | --- | --- |
| `localization-engineering` | `scripts/check_catalogue.py:148` — membership test on `target.get("method")` | `scripts/check_catalogue.py:187–189` |
| `document-translation` | `scripts/check_alignment.py:163` — membership test on `segment.get("kind")` | `scripts/check_alignment.py:219–221` |
| `model-evaluation` | `scripts/evaluate_results.py:192` — membership test on observed `status`; the same risk exists at lines 139 and 141 for case kind and expected status | `scripts/evaluate_results.py:256–258` |

**Contract.** Localization's method promises JSON and exit 2 for unavailable/unsupported input (`references/method.md:46–49`). Translation promises exit 2 for unavailable/unsupported input and says missing/unsupported inputs remain unavailable (`references/method.md:45–49, 67–70`). Model evaluation promises exit 2 when malformed/unavailable/unsupported evidence prevents comparison (`references/method.md:49–53`). These are ordinary unsupported JSON field types, not external runtime failures.

**Minimal changes and observed behavior.**

1. In the valid localization fixture, replace `messages[0].targets[0].method` with `[]`.
2. In the valid translation fixture bundle, replace `extraction.segments[0].kind` with `[]`. The retained reproduction refreshes the extraction file hash and dependent fixture bindings so other identity relationships remain consistent.
3. In the valid model capture fixture, replace `observations[0].status` with `[]`.

Each CLI returns **exit 1, empty stdout, and a traceback ending `TypeError: unhashable type: 'list'`**. The unsupported enum value is used as a set member before its type is checked. The CLI catches `ValueError`, `OSError`, and `UnicodeError`, but not this `TypeError`.

**Impact.** A malformed exported catalogue, extraction, or captured run breaks the machine-readable result contract. Callers cannot inspect a JSON `unavailable` result, and exit 1 is also the documented code for an evaluated conflict/failure. This does not produce a false pass or modify input files, but it does misclassify unavailable input and can abort a batch validator or report parser. The issue occurs with a single field in a small otherwise valid artifact.

**Suggested correction.** Validate enum fields as strings before set membership and raise the helper's `InputError` for unsupported types. Add CLI-level tests with array/object enum values, asserting exit 2, valid JSON with `status: unavailable`, and no traceback. Do not rely only on direct-function tests that expect arbitrary exceptions.

**Evidence.** `repro-results.json` cases `localization-method-array`, `translation-kind-array`, and `model-observed-status-array` retain the exact commands, stdout, stderr, and exit codes. Inputs are in `repro-cases/`. Run:

```bash
python3 -I -B /workspace/scratch/272a711f8ecb/domain-skills-review/data-language/reproduce.py
```

### DL-2 — P3: Spatial residuals can falsely pass after exact integers are silently rounded to float

**Location.** `geospatial-processing/scripts/check_controls.py:49–58`, particularly `value = float(value)` at line 53; residual comparison at lines 141–146.

**Contract.** The helper accepts finite numeric coordinate arrays and nonnegative per-axis tolerances, excluding booleans and nonfinite values (`references/checker.md:24–34`). It declares a pass when supplied controls agree within tolerance (`references/checker.md:42–48`). It specifies no integer precision bound or quantization policy.

**Input.** Use the valid two-axis route metadata, a single control/candidate ID `p`, and:

```json
{
  "expected": [9007199254740992, 0],
  "coordinates": [9007199254740993, 0],
  "axis_tolerances": [0.5, 0]
}
```

The actual reproduction stores these fields in their proper separate controls and candidate objects. Both integers are finite and are preserved exactly by the JSON parser. Their first-axis difference is exactly 1, exceeding the declared tolerance 0.5. The helper converts both to the same binary float and returns:

```json
{
  "status": "pass",
  "points": [{"id": "p", "axis_errors": [0.0, 0.0], "status": "pass"}],
  "failures": []
}
```

The CLI exits 0.

**Impact and practical limit.** This is a genuine false pass within the published finite-number contract. It requires coordinates beyond exact binary64 integer representation; ordinary Earth-scale coordinates expressed in metres are far below this range. Its practical reach is therefore lower than DL-1. It can matter to an interchange using large integer coordinates or scaled units, since the helper accepts arbitrary declared units and frames and reports exact-looking zero residuals.

**Suggested correction.** Preserve integer arithmetic when both values are integers, or explicitly reject numeric values/tolerance combinations that cannot be represented adequately for the promised comparison. Document the chosen numeric domain. Add a regression that rejects this input as unsupported or reports conflict with the correct residual; it must not report zero error and pass. A blanket epsilon added to the tolerance would not address loss of the original values.

**Evidence.** `repro-results.json` case `spatial-large-integer-residual`, with `repro-cases/spatial-controls.json` and `repro-cases/spatial-candidate.json`. The shared reproduction command above runs this case.

## Package-level assessment

| Package | Procedure and standalone assessment | Helper assessment beyond findings |
| --- | --- | --- |
| Source ingestion | Clear acquisition/normalization/replay trigger; excludes unrelated API design, instrumentation, GIS transformation, and translation. Separates clocks, provenance, provider state, transaction/recovery, and live/downstream checks. Local method, checker contract, template, examples, and fixtures are present. | No material finding. Source-file binding, complete identity/revision preservation, duplicate-source conflicts, changed clocks, unavailable/empty distinctions, malformed JSON, strict versioning, and relevant timestamp boundaries are covered by inspected code and executed tests. The helper explicitly excludes values/units, actual provider provenance, storage correctness, and freshness qualification. |
| Geospatial processing | Clear coordinate/datum/unit/coverage procedure; explicitly excludes AI-search “GEO” and renderer-only asset work. Keeps fitted controls distinct from withheld controls and preserves nodata. The helper's limited frame/residual scope is explicit. | DL-2 affects the stated numeric domain. Otherwise inspected behavior correctly distinguishes metadata/ID/nodata mismatches, refuses unresolved frame or vertical-reference labels, rejects fit/control overlap, and converts arithmetic overflow into conflict. It does not claim transformation, geodesic, field, or full-region accuracy. |
| Localization engineering | Clear application-localization trigger and document-translation exclusion. Runtime/compiler, request isolation, locale routing, stale loading, cache, RTL, preserved state, and review provenance are transferable procedures. | DL-1. Source/context, target-locale, review, placeholder-set, protected-literal presence, and locale-coverage checks have appropriately limited claims. Drafts remain explicit. Native compilation, linguistic meaning, and actual application coverage/runtime are not claimed. I did not treat the helper's deliberately limited placeholder/protected-literal checks as linguistic validation. |
| Document translation | Clear acquired-source/extraction/translation/export progression; stable IDs and exact source/extraction/target/glossary review bindings avoid position-based reassignment. Preserves originals/history and separates structural checking from review/rendering/publication. | DL-1. Inspection and tests cover missing/stale files, hash changes, coverage/order/duplicate segments, stale reviews, boolean anchors, and directory/symlink escape. The helper does not claim extraction fidelity, language quality, review authenticity, publication rights, or rendered-export inspection. |
| Model evaluation | Clear product-model qualification trigger and coding-agent/model-training exclusions. Defines task gates, case splits, recorded failure denominators, run/configuration identity, resources, and integration boundaries. | DL-1. Exact typed fact equality, extra/missing facts, mismatched identities, capture-ID reuse, missing observations, required resource measurements, hard resource gates, and unmeasured metrics are handled as documented in the exercised cases. Synthetic fixtures are not presented as live model performance or general superiority. |

Each package imports only the Python standard library in its optional helper and contains its own tests/fixtures. All **39 package-local Markdown references** checked outside the excluded observation reports exist and stay inside their respective package directories. External provenance links are contextual and are not required to execute the helpers.

## Executed verification

Command run separately from each reviewed package directory:

```bash
python3 -I -B -m unittest discover -s tests -p 'test_*.py' -v
```

| Package | Tests passed | Exit code | Retained output |
| --- | ---: | ---: | --- |
| Source ingestion | 12 | 0 | `source-ingestion-tests.txt` |
| Geospatial processing | 13 | 0 | `geospatial-processing-tests.txt` |
| Localization engineering | 12 | 0 | `localization-engineering-tests.txt` |
| Document translation | 12 | 0 | `document-translation-tests.txt` |
| Model evaluation | 15 | 0 | `model-evaluation-tests.txt` |

Runtime: Python `3.12.14`. `test-summary.json` retains the runtime and per-suite results. The `-B` flag avoids creating bytecode artifacts in the immutable snapshot. The shipped tests write changed cases only to temporary directories. The independent reproduction writes solely into this review directory and gives every child helper a ten-second timeout.

A bounded additional JSON-depth probe (1,100 nested arrays in an unused property, approximately 2.2 KiB) returned the documented unavailable result in the three helpers tested. It is not a finding and is not evidence that every nesting depth is safe. Its observed output is retained rather than extrapolated into an untested crash claim.

## Review limitations

- Read the actual five `SKILL.md` files, local method/checker contracts, worked examples, output templates, agent metadata, helper code, fixtures, test code, and acceptance specifications. The acceptance specifications were not executed as agent tasks.
- Did not use the packaged `tests/observations-2026-12-01.md` files or external trial reports as evidence, and did not rely on the acceptance files' author-recorded pass claims. The unit results above are independently observed.
- Did not retrieve the external pattern-provenance repositories or authenticate their historical assertions. This review assesses the self-contained instructions and helpers, not whether an external project's lessons were accurately attributed.
- No live source ingestion, GIS transformation, SSR/native execution, document OCR/rendering/linguistic review, model call, or deployment was performed. No such completion is inferred from the passing helper tests.
- No data-loss behavior was found in the read-only helpers. This is a bounded code and negative-case review, not exhaustive fuzzing, filesystem-race analysis, or broad numeric verification.
- The snapshot identity was supplied by the parent review; this subreview did not independently authenticate the repository extraction against the Git object database.
