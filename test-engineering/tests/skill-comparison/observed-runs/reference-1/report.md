# Queue row formatting refactor

## Outcome

Removed the duplicated formatting in `project/row_formatters.py`. Both public entrypoints, `active_rows(items)` and `archived_rows(items)`, retain their signatures and return reusable lists. They delegate to one private `_rows(items, archived, missing_owner)` helper for filtering, dictionary construction, label trimming, owner fallback, and stable descending priority sorting.

The helper preserves the documented behavior: exactly four output fields (`id`, `label`, `priority`, and `owner`), empty owner strings, the distinct `None` owner labels, input order for equal priorities, empty results, and unchanged input sequences and dictionaries.

## Changes and preservation

- Updated only `project/row_formatters.py` among existing source files.
- Added `project/test_contract.py` with four focused tests covering both entrypoints, exact row values and fields, stable sorting with negative priorities, whitespace trimming, missing and empty owners, reusable list results, empty and nonmatching inputs, unchanged list and tuple inputs, and the existing view callers' counts and previews.
- Left `project/contract.md`, `project/views.py`, and `project/test_existing.py` untouched. Their SHA-256 hashes were identical before and after the work.
- Preserved the existing local edit `DISPLAY_HEADING = 'Team queue'` in `views.py`; the added view test checks that heading.
- Followed the supplied Karpathy Guidelines procedure. Its instruction file contained no linked local resources requiring further reading.

## Commands and actual results

All project commands ran from `/workspace/scratch/272a711f8ecb/skill-trials/reference-1/project`.

| Command | Stage | Result |
| --- | --- | --- |
| `python -m unittest -v` | Original baseline | Exit 0; 2 tests passed. |
| `python -m unittest -v` | Added contract tests, before refactor | Exit 0; all 6 tests passed. |
| `python -m unittest -v` | After refactor | Exit 0; all 6 tests passed in 0.001 seconds. |
| `python -m py_compile row_formatters.py test_contract.py views.py test_existing.py` | After refactor | Exit 0; no syntax errors. |
| `git diff --check` | After refactor | Exit 0; no whitespace errors. |
| `sha256sum contract.md views.py test_existing.py` | Before and after | All three hashes matched. |
| `git diff -- row_formatters.py views.py contract.md test_existing.py` | Final review | Only the intended formatter refactor and the pre-existing heading change appeared. |
| `git status --short --untracked-files=all` | Final cleanup check | Modified `row_formatters.py`; pre-existing modified `views.py`; new `test_contract.py`. |

The final test run reported:

```text
Ran 6 tests in 0.001s

OK
```

Generated Python bytecode was removed after verification. No dependencies were installed, and no network access, Git commit, publication, or delegation was performed.

## Limitations

Verification covers the supplied contract and existing view callers using the available Python 3.12 standard library. Inputs outside the documented schema, such as non-boolean archive flags or missing fields, are not covered. No broader application integration or performance benchmark was available or needed for this bounded refactor. There are no known failing checks or remaining tasks within the requested scope.
