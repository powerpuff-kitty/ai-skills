# Focused review of data/language corrections

## Decision

**DL-1 and DL-2 are resolved in the supplied fixed copy, within their reviewed scope.** The original malformed enum inputs now return the documented JSON `unavailable` result and exit 2. The original spatial integer counterexample is rejected as unsupported instead of receiving a false pass. I found no material regression in the changed paths or the focused adjacent checks.

This is a correction review of `/workspace/scratch/272a711f8ecb/domain-skills-review/fixed-data-language`, compared with the originally reviewed snapshot `b25015d82af98ccb1d11dc4da6821f9cac004f7f`. It is not a new whole-repository review or a claim that the fixed copy is a published Git revision.

## Source identity and immutability

The fixed copy's `source-sha256.json` has SHA-256:

```text
69e8687b07799a2c1c27db91b17d84ee2dbc789d9fe0011cc408c66c6f4ab3ea
```

All **55 listed files matched** their declared hashes before and after the recheck. The before/after inventories were identical, with no unlisted files. Neither the original snapshot nor the fixed copy was edited.

| Corrected helper | SHA-256 |
| --- | --- |
| `localization-engineering/scripts/check_catalogue.py` | `c151e5d9df1d7861c5d562677a0ebaa1fa9d63ed765f9846236b126c6c2db0a9` |
| `document-translation/scripts/check_alignment.py` | `951a4aefd7cdb870f4fa071bc6b1e07180c0c10b176955aabdebe979a2696890` |
| `model-evaluation/scripts/evaluate_results.py` | `dd754ad76f8832f88e3cf2f4fe6f0feb3dd89ce14446dc54e7e46da77d25ccf6` |
| `geospatial-processing/scripts/check_controls.py` | `ab4ce531ca0cebf1fdcbdf9292b608496b058381a44da6eaadda23d416b5ee7e` |

The changed spatial checker contract has SHA-256 `ed226bfdac90dc8489ced02cab71af9ec2b781fb488e98ad8c80f17a61a74530`.

Full manifest verification and changed-path identities are retained in `fix-source-identities.json`; the raw before/after verification is also in `fix-recheck-results.json`. `fix-diff.txt` retains the reviewed helper, regression-test, and spatial-contract diffs. The updated observation reports and author-recorded test claims were not used as evidence; their bytes were only included in manifest verification.

## Finding dispositions

### DL-1 — Resolved: malformed enum values return unavailable

The correction routes the affected fields through each helper's existing nonempty-string validator before set membership:

- Localization: `check_catalogue.py:148–150`, target translation `method`.
- Document translation: `check_alignment.py:163–165`, source segment `kind`.
- Model evaluation: `evaluate_results.py:139–144`, case `kind` and `expected_status`; `evaluate_results.py:193–195`, observed `status`.

For supported string values the existing comparisons and scoring paths remain unchanged. Arrays, objects, booleans, nulls, numbers, and unsupported strings produce `InputError`, which the CLI already maps to JSON `unavailable` and exit 2. The fix validates the field rather than broadly swallowing arbitrary `TypeError` exceptions.

**Original input results:**

| Original reproduction | Previous result | Fixed result |
| --- | --- | --- |
| `messages[0].targets[0].method = []` | Uncaught `TypeError`, empty stdout, exit 1 | JSON `unavailable`, reason `translation method must be a nonempty string`, exit 2, empty stderr |
| `extraction.segments[0].kind = []` | Uncaught `TypeError`, empty stdout, exit 1 | JSON `unavailable`, reason `source segment kind must be a nonempty string`, exit 2, empty stderr |
| `observations[0].status = []` | Uncaught `TypeError`, empty stdout, exit 1 | JSON `unavailable`, reason `observed status must be a nonempty string`, exit 2, empty stderr |

These runs use the exact retained original repro input files. Only helper paths and unchanged fixture paths were redirected to the fixed copy.

The new CLI regressions additionally exercise six malformed/unsupported values across all five corrected enum fields: `[]`, `{}`, `true`, `null`, `7`, and `"unsupported"`. All 30 value/field subcases passed both direct validation and CLI assertions.

The three CLI entry points now also catch `RecursionError` from input reading/evaluation and emit `unavailable` with an explicit nesting reason. Focused regression tests passed for 10,000 nested arrays in the catalogue, a referenced extraction artifact, a model suite, and a model run. The original 1,100-level probes still return their previous ordinary unavailable outcomes; those probes were not prior findings.

### DL-2 — Resolved under the explicit integer input limit

`geospatial-processing/scripts/check_controls.py:49–60` now rejects exact Python/JSON integers outside `[-(2^53−1), 2^53−1]` before conversion to float. The shared validator applies to both coordinate inputs and tolerances. `references/checker.md:30–38` documents this restriction and directs users toward a suitable local frame or a precision-preserving tool for larger integers.

The original controls/candidate pair `9007199254740992` versus `9007199254740993`, with first-axis tolerance `0.5`, now returns:

```json
{
  "status": "unavailable",
  "error": "expected integer is outside the exact floating-point comparison range"
}
```

The actual JSON also retains the existing scope statement. Exit code is 2 and stderr is empty. The helper no longer reports zero residual and pass for this pair.

Eight independent CLI boundary cases corroborate the new domain:

| Case | Observed result |
| --- | --- |
| Equal coordinates at `+(2^53−1)` | Pass, exit 0 |
| Equal coordinates at `−(2^53−1)` | Pass, exit 0 |
| Adjacent supported positive integers with tolerance `0.5` | Conflict, exit 1 |
| Adjacent supported negative integers with tolerance `0.5` | Conflict, exit 1 |
| Positive just-outside integer in controls | Unavailable, exit 2 |
| Negative just-outside integer in controls | Unavailable, exit 2 |
| Positive just-outside integer in candidate | Unavailable, exit 2 |
| Negative just-outside integer in candidate | Unavailable, exit 2 |

This disposition closes the exact-integer loss identified by DL-2. It does not assert arbitrary-precision decimal arithmetic; accepted floating-point inputs retain the existing floating-point comparison behavior.

## Focused test execution

Runtime: Python **3.12.14**. The recheck ran **17 selected unit tests**, including all nine newly added regressions and eight adjacent tests for accepted fixtures, CLI outcomes, numeric rejection, or arithmetic overflow. All passed.

| Package | Selected tests passed | Purpose |
| --- | ---: | --- |
| Localization engineering | 4 | New enum/nesting regressions, draft/review distinction, existing CLI status behavior |
| Document translation | 3 | New enum/nesting regressions, independent language and draft fixture behavior |
| Model evaluation | 6 | All three enum regressions, suite/run nesting, accepted capture behavior, existing pass/fail/unavailable CLI outcomes |
| Geospatial processing | 4 | New integer regression, ordinary fixture pass, finite/nonboolean numeric validation, residual overflow conflict |

Also reran all seven retained original repro commands, including the three non-finding depth probes, and the eight new spatial boundary cases described above. Raw commands, stdout, stderr, exit codes, boundary input objects, and source identities are in `fix-recheck-results.json`. Per-package raw selected-test logs are saved as `fix-<package>-tests.txt`.

To reproduce the recheck:

```bash
python3 -I -B /workspace/scratch/272a711f8ecb/domain-skills-review/data-language/fix_recheck.py
```

The runner only writes review output beside itself and temporary boundary inputs outside the source copies. It gives each child process a 30-second limit and disables bytecode generation for imports from the fixed copy.

## Limits

The review was limited to the reported enum and integer risks, the added nesting handling, changed helper/test/contract code, and adjacent behavior needed to assess regressions. The unaffected source-ingestion package was not re-reviewed. No live providers, model calls, GIS transforms, document renderers, linguistic reviews, or application runtimes were invoked. No new broad fuzzing, filesystem-race analysis, or whole-domain numeric certification was performed. The clean disposition applies to the exact file identities recorded above.
