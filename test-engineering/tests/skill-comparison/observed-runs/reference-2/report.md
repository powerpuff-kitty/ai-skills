# Row formatter refactor report

## Outcome

Removed duplicated formatting in `project/row_formatters.py` while retaining both public entrypoints, `active_rows(items)` and `archived_rows(items)`, with their existing signatures and documented behavior. All six tests pass.

## Changes

- Added one private helper, `_format_rows(items, archived, missing_owner)`, for archive filtering, dictionary construction, label trimming, owner fallback, and stable descending priority sorting.
- Kept the public functions as small wrappers that supply the appropriate archive state and missing-owner text: `Unassigned` for active rows and `Former member` for archived rows.
- Preserved empty owner strings, reusable list results, exact output fields, input order for tied priorities, and input immutability.
- Added `project/test_row_formatters.py` with four focused contract tests covering both entrypoints, mixed archive states, stable ties, negative priorities, whitespace trimming, owner handling, empty and fully filtered inputs, list reuse, list/tuple input immutability, independent output dictionaries, and the existing views' count and slicing behavior.
- Left `contract.md`, `views.py`, and `test_existing.py` unchanged, including the accepted `Team queue` heading. SHA-256 values matched before and after the work.

## Procedure and scope

Read and applied the supplied `procedure/SKILL.md` (Karpathy Guidelines), then read the contract, both source modules, and the existing tests. The procedure contained no linked local resources. Work remained limited to the supplied project and procedure, plus this explicitly requested report. No network access, package installs, Git commits, or delegation occurred.

## Actual checks and results

All commands below ran from `/workspace/scratch/272a711f8ecb/skill-trials/reference-2/project`.

| Stage | Command | Result |
| --- | --- | --- |
| Existing baseline | `python -B -m unittest -v` | Exit 0; 2 tests passed. |
| Added contract coverage, before refactor | `python -B -m unittest -v` | Exit 0; 6 tests passed. |
| After refactor | `python -B -m unittest -v` | Exit 0; 6 tests passed. |

The following standard-library command ran before and after changes, with exit 0 and identical output:

```bash
python -B -c "import hashlib, pathlib; print({name: hashlib.sha256(pathlib.Path(name).read_bytes()).hexdigest() for name in ('contract.md', 'views.py', 'test_existing.py')})"
```

| Protected file | SHA-256 before and after |
| --- | --- |
| `contract.md` | `e550b91a984b6641c3e8457384f54197a5620fc69658e3b35ca21c15be9056a5` |
| `views.py` | `5cb8beae1559a0522524b5d911cc1e515b1852c360bfd3476e87b8ffd81ed5ec` |
| `test_existing.py` | `c5f612be91d921a9faefed57b08e6afa59c39c1fead8d43d96da588e3a3c82e9` |

Also inspected the final `row_formatters.py` with `cat row_formatters.py`; it contains both public wrappers and one shared implementation.

## Limitations

Verification covers the supplied contract and existing Python view callers. Inputs outside the documented types, including non-boolean archive flags or missing fields, are outside this task's compatibility guarantee. No external integrations or performance benchmarks were required or run.
