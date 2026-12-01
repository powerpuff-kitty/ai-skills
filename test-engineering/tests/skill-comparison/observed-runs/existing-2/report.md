# Row formatting refactor report

## Outcome

Removed the duplicated filtering, row construction, and sorting from `row_formatters.py`. Both public entrypoints remain available with their original signatures and contract behavior. All six tests pass.

## Scope and authority

- Project: `/workspace/scratch/272a711f8ecb/skill-trials/existing-2/project`.
- Revision identity: the supplied local project snapshot; no revision identifier was supplied or inferred.
- Applied procedure: `/workspace/scratch/272a711f8ecb/skill-trials/existing-2/procedure/SKILL.md` and its linked `references/review-guide.md`.
- Accepted behavior: `contract.md`, the existing view callers, and the existing tests. The explicit task authorized changes to `row_formatters.py`, focused new tests, and standard-library checks.
- Detected language and test tooling: Python, with `unittest`; the interpreter reported Python **3.12.14**. The project inventory contained no formatter, linter, typechecker, or quality-baseline configuration.

## Changes

### `row_formatters.py`

Introduced the private `_formatted_rows(items, archived, default_owner)` helper. `active_rows(items)` delegates with `archived=False` and `default_owner='Unassigned'`; `archived_rows(items)` delegates with `archived=True` and `default_owner='Former member'`.

The helper builds fresh dictionaries with exactly `id`, `label`, `priority`, and `owner`, strips labels, preserves empty owner strings, substitutes only `None` owners, and returns a sorted list. It retains the existing negative-priority sort key, so priorities descend and equal priorities retain input order. It reads the input sequence and dictionaries without modifying them.

### `test_row_contract.py`

Added four focused standard-library tests covering:

- Exact output dictionaries, filtering, label trimming, both owner fallbacks, empty owner strings, descending priorities, and stable ties in both archive states.
- Concrete independent lists and dictionaries, repeat calls, and preservation of input values, sequence order, and dictionary identities, including after output mutation.
- Empty input returning an empty list for both entrypoints.
- Existing views' counts and sliced previews, including the accepted `Team queue` heading.

`contract.md`, `views.py`, and `test_existing.py` were not edited. Their final text matched snapshots taken before the refactor.

## Evidence and finding

The original `active_rows` and `archived_rows` implementations repeated the same four-field dictionary construction and sorting operation, with only archive selection and the missing-owner label differing. This is direct source evidence for the duplication explicitly identified by the accepted project contract.

- Category: duplication and maintainability.
- Severity: low; the existing behavior passed its initial tests.
- Confidence: high; the duplicated source and requested removal were explicit.
- Authority: enforceable as a requested project-contract change, rather than a generic style preference.
- Rule identifiers: no Harness rule ID or native analyzer diagnostic was supplied; none was invented.
- Remediation: consolidate the shared implementation behind the two existing public entrypoints.
- Status: addressed; compatibility checks pass.

## Actual commands and results

Commands below ran with working directory `/workspace/scratch/272a711f8ecb/skill-trials/existing-2/project`.

| Command | Scope and result | Exit status |
| --- | --- | --- |
| `rg --files .` | Initial inventory: the formatter, views, contract, and existing tests. | 0 |
| `rg --files --hidden -g '!.git/**' .` | Configuration inventory: the same four files; no project quality-tool configuration found. | 0 |
| `python -B -m unittest -v` | Before edits: **2 tests passed**. | 0 |
| `python -B -` | Inline script using `json`, `platform`, and `pathlib`: captured pre-edit file text and reported Python **3.12.14**. | 0 |
| `python -B -m unittest -v` | After edits: **6 tests passed** in 0.001 seconds. | 0 |
| `python -B -` | Inline script using `pathlib` and `difflib`: asserted the contract, views, and existing tests matched the captured text, then printed the formatter diff. All assertions passed; the diff was reviewed. | 0 |

The procedure, its linked guide, and all four original project files were also read with `cat`. Those reads completed successfully.

## Limitations

- Validation is bounded to this small supplied Python project and the valid input types defined by its contract. Behavior for malformed records or non-boolean archive flags was not evaluated.
- Formatter, linter, typechecker, quantitative complexity, and automated duplication analysis are **not checked**; no such configured tools were present and none were installed. This report does not imply a broader quality pass.
- There were no blocked checks. No external resources, network, package installations, Git commits, publication, or delegation were used.
