# Independent correction review — F1 and F2

## Scope and result

Reviewed `/workspace/scratch/272a711f8ecb/skill-correction-review` at **`2d85ba2b41f463f373e20384b17b0356092c0b4e`**, comparing only the two changed checkers and their new regression cases with the previously reviewed `8f4587c`. Date: 2026-12-01. The original implementation review remains unchanged.

**F1 and F2 are resolved for the reproduced conditions. No new defect was found within this correction-review scope.** The two affected suites pass **53 tests**. Independent probes confirmed ordinary local-helper imports, separation between repeated trial imports, restoration after import failures, and rejection of linked snapshot roots and ancestors through the CLI.

I did not inspect the active author worktree or other trial outputs, modify authored source, use the network, install dependencies, or delegate. Disposable candidates and snapshots were created outside the reviewed worktree. Its final status was clean.

## F1 — Resolved: local helper imports and repeated-trial separation

**Changed source:** `test-engineering/tests/skill-comparison/check_queue_contract.py`, lines 16–55.

The checker now registers modules before executing them, adds the target directory to the import path for assessment, and uses `project_imports()` to remove and subsequently restore pre-existing modules with names owned by the trial. Its `finally` block removes the trial's loaded modules and restores the original import path and pre-existing module objects.

### Original reproduction rerun

I rebuilt the original valid extraction in a temporary copy of the queue fixture: `row_common.py` owns `format_rows(items, archived, missing_owner)`, and `row_formatters.py` retains `active_rows()` and `archived_rows()` as wrappers with their distinct missing-owner values. The shared implementation preserves archive filtering, stripped labels, empty owner strings, stable descending priority, materialized lists, and input preservation.

The unmodified corrected checker was invoked in three ways:

| Invocation context | Exit | Result |
| --- | --- | --- |
| Absolute checker and candidate paths, working directory outside the candidate | 0 | All seven contract assertions passed |
| Absolute checker and candidate paths, working directory inside the candidate | 0 | All seven contract assertions passed |
| `python3 -I` with absolute checker and candidate paths | 0 | All seven contract assertions passed |

This directly reverses the former `ModuleNotFoundError: No module named 'row_common'` with zero checks. The target directory does not have to be supplied through external `PYTHONPATH` configuration.

### Independent import-separation probes

These probes used the unchanged checker in one Python process:

| Probe | Actual observation |
| --- | --- |
| Alternate two directories containing the same helper-module names: correct fallback versus deliberately incorrect archived-owner fallback | `pass, fail, pass, fail, pass` |
| Repeat with a `queue_common` package whose `__init__.py` imports `.implementation` | `pass, fail, pass` |
| Inspect module state after the adjacent-module sequence | `row_common`, `row_formatters`, and `views` absent from `sys.modules`; original `sys.path` restored |
| Inspect module state after the package sequence | Package and package submodule removed; original `sys.path` restored |
| Pre-populate `sys.modules` with sentinel objects under `row_common`, `row_formatters`, and `views`, then assess the valid candidate | Candidate passed using its own code; each pre-existing sentinel object was restored by identity |
| Import a helper and then raise a synthetic `RuntimeError` during candidate-module initialization | Exception propagated as expected; all three sentinel objects and the original import path were restored |
| After successful trials, assess a new directory that imports `row_common` but contains no helper | `ModuleNotFoundError` for `row_common`; a previous trial's helper was not reused |

The new authored tests independently cover CLI support for a local helper and separation between two directories with different helper contents. The probes above additionally cover the original extraction, package-relative imports, success/failure alternation, missing helpers, and cleanup when initialization raises.

**Disposition:** Close F1 for the ordinary local-source import and sequential-assessment conditions reviewed here. The checker continues to execute trusted trial Python; these checks do not establish sandboxing or complete process isolation, which the source explicitly disclaims.

## F2 — Resolved: linked snapshot roots and ancestors

**Changed source:** `adapter-sync/scripts/check_adapter_sync.py`, lines 48–51.

Before checking directory existence or reading snapshot files, `compare()` now examines each absolute root and its parent paths. A linked root or ancestor raises the documented unavailable-input condition. The check applies to both before and after snapshots.

I created otherwise valid before/after snapshots with identical `AGENTS.md` contents and the reviewed Claude import in the after snapshot, then exercised the actual CLI:

| Supplied snapshot path condition | Exit | JSON status |
| --- | --- | --- |
| Ordinary absolute before/after paths | 0 | `pass` |
| Ordinary relative before/after paths | 0 | `pass` |
| Symlink as before root | 2 | `unavailable` |
| Symlink as after root | 2 | `unavailable` |
| Symlink in before path's ancestor | 2 | `unavailable` |
| Symlink in after path's ancestor | 2 | `unavailable` |
| Relative path naming a linked root | 2 | `unavailable` |
| Relative path through a linked ancestor | 2 | `unavailable` |
| Linked ancestor followed by a path containing `..` | 2 | `unavailable` |

Every linked-path result supplied the reason `linked snapshot roots or ancestors are not supported`, contained no completed snapshot-check rows, and produced no stderr or traceback. The original root-symlink reproduction therefore now returns exit 2 instead of exit 0. Ordinary valid snapshot paths still pass.

The two new authored regression cases cover a linked root and a linked ancestor through the direct `compare()` API. Existing child-symlink and relative-path escape tests also remain passing.

**Disposition:** Close F2 for the Linux directory-symlink cases tested. The implemented policy now matches the documented linked-input rejection for roots and ancestors as well as descendants.

## Executed checks and source integrity

Runtime: **Python 3.12.14**. The test and probe processes used `PYTHONDONTWRITEBYTECODE=1`; authored source was read-only throughout.

| Command/check | Result |
| --- | --- |
| `python3 -m unittest discover -s adapter-sync/tests -v` | 45 tests passed |
| `python3 -m unittest discover -s test-engineering/tests/skill-comparison -p 'test_*.py' -v` | 8 tests passed |
| Independent local-module/package import probes described above | Expected accepted/rejected outcomes and state restoration observed |
| Nine snapshot CLI path probes described above | Expected exit states and JSON results observed |
| `git diff --check 8f4587c 2d85ba2` | Exit 0 |
| `git status --porcelain` after verification | Empty; worktree clean |
| `git rev-parse HEAD` | `2d85ba2b41f463f373e20384b17b0356092c0b4e` |

Only four authored files changed from the earlier reviewed snapshot: the two checkers and their respective test files. I did not rerun unrelated refactoring or design-system checks, native-host loading, browser/Vue execution, model trials, or cross-platform filesystem tests. Their earlier evidence and limits are unaffected by this narrowly scoped correction review.

This report applies to the named commit. Any subsequent change to the corrected code should be checked against the relevant conditions again.
