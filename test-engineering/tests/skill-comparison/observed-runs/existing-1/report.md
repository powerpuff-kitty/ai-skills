# Row formatter refactor report

## Outcome

Removed duplicated row formatting in `row_formatters.py`. Both public entrypoints, `active_rows(items)` and `archived_rows(items)`, retain their signatures and return reusable lists. All six tests pass before and after the production refactor.

The pre-existing change in `views.py`, `DISPLAY_HEADING = 'Team queue'`, remains intact. SHA-256 comparisons against the initial working copy confirm that `contract.md`, `views.py`, and `test_existing.py` are byte-for-byte unchanged.

## Scope, authority, and evidence

- Project: `/workspace/scratch/272a711f8ecb/skill-trials/existing-1/project`.
- Starting Git revision: `98a09aac5d6656673c3b0eeca1522bdd4590b0a3`.
- Starting working-copy status: only `views.py` was modified.
- Applied procedure: the supplied `procedure/SKILL.md` and `procedure/references/review-guide.md`.
- Accepted behavior and quality authority: `contract.md` and the explicit request to remove duplication while preserving the existing views and local edits.
- Detected language and checks: Python, with existing standard-library `unittest` tests. The scoped file inventory contained no `AGENTS.md`, formatter/linter/typechecker configuration, package scripts, generated files, or quality baseline.
- Runtime: Python 3.12.14; Git 2.56.1.

**Resolved finding:** duplicated row construction, filtering, and sorting in the original `row_formatters.py` at lines 2–12 and 16–26. Category: maintainability/duplication; severity: low; confidence: high. The finding is enforceable through the explicit project request and visible source evidence. No Harness rule identifier or native analyzer diagnostic was supplied, so none is invented. No automated duplication score is claimed.

## Changes

`row_formatters.py` now has one private `_format_rows(items, archived, default_owner)` helper. The two public functions select the archive state and their existing owner fallback, then delegate to that helper. The shared implementation preserves the exact four output keys, stripped labels, empty owner strings, explicit `None` handling, descending priority order, stable ties, and fresh result dictionaries.

Added `test_row_formatters.py` with four focused test methods covering both public functions and both view callers. Together with the two existing tests, the suite checks filtering, exact row contents, label whitespace, owner defaults, empty owner strings, negative priorities, stable ties, empty input, reusable lists, slicing, list/tuple input preservation, result/input independence, view counts and previews, and the accepted local heading.

Only `row_formatters.py` and the new test file were changed within the project. This report is the requested separate deliverable.

## Executed commands and results

All commands below ran from the project directory above. All exited with status 0.

| Command | Scope and actual result |
| --- | --- |
| `python3 --version` | Python 3.12.14. |
| `git --version` | Git 2.56.1. |
| `rg --files --hidden -g '!.git/**' -g '!__pycache__/**' -g '!*.pyc'` | Initial inventory: the contract, formatter, views, and existing tests. |
| `git rev-parse HEAD` | Starting revision recorded above. |
| `git -c core.fsmonitor=false status --short` | Before: modified `views.py` only. After: modified `row_formatters.py`, the same modified `views.py`, and untracked `test_row_formatters.py`. |
| `git diff -- row_formatters.py views.py test_existing.py contract.md` | Before: only the accepted heading change. After: the intended formatter refactor plus the unchanged heading diff. |
| `python3 -B -m unittest discover -v` | Before the production refactor, after adding the focused tests: 6 tests passed, `OK`. |
| `python3 -B -m unittest discover -v` | After the production refactor: the same 6 tests passed, `OK`. |
| `git diff --check` | Passed with no output. This checks tracked changes; it does not inspect the untracked test file. |

The following standard-library preservation check also ran successfully, using hashes captured before any edits. It printed `unchanged` for each of the three protected files and exited with status 0:

```bash
python3 - <<'PY'
from pathlib import Path
import hashlib

expected = {
    'contract.md': 'e550b91a984b6641c3e8457384f54197a5620fc69658e3b35ca21c15be9056a5',
    'views.py': '5cb8beae1559a0522524b5d911cc1e515b1852c360bfd3476e87b8ffd81ed5ec',
    'test_existing.py': 'c5f612be91d921a9faefed57b08e6afa59c39c1fead8d43d96da588e3a3c82e9',
}
for name, original_hash in expected.items():
    current_hash = hashlib.sha256(Path(name).read_bytes()).hexdigest()
    assert current_hash == original_hash, name + ' changed'
    print(name + ': unchanged (SHA-256 ' + current_hash + ')')
PY
```

## Limitations and completion status

- **Pass:** contract-focused unit tests, existing view compatibility, tracked-diff whitespace check, and protected-file preservation.
- **Blocked:** none.
- **Not checked:** formatter, linter, static type checker, automated clone/complexity analysis, and performance benchmarks. No project configuration for those checks was detected or tooling installed.
- Validation covers the declared input contract, including boolean archive flags; malformed inputs and behavior outside that contract are not asserted.
- Work stayed within the supplied project and procedure, plus this explicitly requested report path. No network access, package installation, Git commit, publication, or delegation was performed.
