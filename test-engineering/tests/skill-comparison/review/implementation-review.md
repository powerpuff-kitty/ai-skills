# Independent implementation review

## Scope and verdict

Reviewed detached worktree `/workspace/scratch/272a711f8ecb/skill-implementation-review` at `8f4587c`, against baseline `804330f03ef9bc09c5e0908b53d91e467df10c03`, on 2026-12-01. The review covered the changed procedures, worked resources, fixtures, validators and executable checks. I did not inspect the active author worktree or other trial outputs, change authored source, use the network, install dependencies, commit, or delegate.

**Two concrete defects were reproduced:** the controlled-comparison evaluator rejects a valid extraction into a local helper module, and the snapshot checker accepts a symlinked snapshot root despite documenting rejection of symlinked inputs. The first can misclassify legitimate trial artifacts. The second is a narrower mismatch between documented and implemented input handling.

The scoped shipped suites pass: **64 tests** in total. The same 64 tests pass from separate temporary copies of each complete skill folder, with Python isolated mode and no sibling skills present. Those passes do not resolve the two cases below because the shipped tests do not exercise them.

## Findings

### F1 — P2: The queue evaluator rejects valid refactors that import a new local helper

**Path:** `test-engineering/tests/skill-comparison/check_queue_contract.py`, lines 14–27.

**Condition:** A participant removes duplicate row formatting by extracting it into an adjacent module, such as `row_common.py`, and keeps `active_rows` and `archived_rows` as compatible wrappers. This is within the fixture's structural goal and does not add a dependency.

**Defect:** `load_module()` executes `row_formatters.py` using an importlib spec, but `assess()` does not establish the trial directory as an import location. Invoking the checker through its supplied CLI from outside that directory therefore cannot resolve the candidate's normal local imports. The CLI reports a failed artifact before running any behavioral check. This also happens if the caller changes its working directory to the candidate but executes the checker by its absolute script path without configuring `PYTHONPATH`, since that script's directory occupies `sys.path[0]`.

**Impact:** A behavior-preserving modular extraction can be scored as a failed trial solely because of the evaluator's loading arrangement. That biases a comparison between procedures which choose different valid code structures and makes the checker unsuitable as the sole behavioral result until corrected.

**Observed reproduction:**

1. Copy `test-engineering/tests/skill-comparison/fixtures/queue-export` into a temporary directory.
2. Add `row_common.py`:

```python
def format_rows(items, archived, missing_owner):
    rows = []
    for item in items:
        if item['archived'] != archived:
            continue
        rows.append({
            'id': item['id'],
            'label': item['label'].strip(),
            'priority': item['priority'],
            'owner': item['owner'] if item['owner'] is not None else missing_owner,
        })
    return sorted(rows, key=lambda row: -row['priority'])
```

3. Replace only the copied `row_formatters.py` with:

```python
from row_common import format_rows


def active_rows(items):
    return format_rows(items, False, 'Unassigned')


def archived_rows(items):
    return format_rows(items, True, 'Former member')
```

4. `python3 -m unittest test_existing.py`, run in the temporary candidate, passes both supplied tests.
5. From the collection root, run `python3 test-engineering/tests/skill-comparison/check_queue_contract.py /absolute/path/to/temporary-candidate`.

Actual output, exit 1:

```json
{
  "status": "fail",
  "checks": [],
  "error": "ModuleNotFoundError: No module named 'row_common'"
}
```

As a control, I loaded the unchanged checker with the candidate directory temporarily inserted into `sys.path` and called `assess()` on the same candidate. **All seven existing contract checks passed.** The inserted helper filters the boolean archive flag, preserves stable sorting and distinct fallback values, returns new lists/dictionaries, and does not mutate the supplied input.

**Correction:** Run evaluation with the target project's ordinary local import semantics, preferably in a fresh subprocess with an explicit target import path and correctly registered modules. Keep imports isolated between trial arms. Add this adjacent-module extraction as a known valid candidate so the evaluator accepts legitimate structural changes as well as rejecting regressions.

### F2 — P3: A symlinked snapshot root bypasses the documented linked-input rejection

**Paths:** `adapter-sync/scripts/check_adapter_sync.py`, lines 30–39 and 46–53; documented guarantee in `adapter-sync/references/worked-sync.md`, lines 51–56.

**Condition:** `--before` or `--after` names a symlink to a directory. The selected files inside that directory are ordinary files.

**Defect:** `Path.is_dir()` follows the root symlink. `read_file()` tests only the descendants it appends to `root`, never `root` itself. Therefore a linked snapshot root is followed and can produce `status: pass`, whereas the worked reference says symlinked inputs are rejected.

**Impact:** A caller cannot rely on the documented rejection policy at the snapshot boundary. The checker reads the referent even when the supplied snapshot path itself is linked. The helper is read-only and its output contains hashes rather than file contents; this is a bounded input-contract defect, not evidence that the helper writes files or exposes their contents.

**Observed reproduction:** Create two real temporary directories with identical `AGENTS.md` contents; add `CLAUDE.md` containing `@AGENTS.md\n` to the after directory. Create `before-link` as a directory symlink to the real before directory, then run:

```sh
python3 adapter-sync/scripts/check_adapter_sync.py \
  --before /absolute/path/to/before-link \
  --after /absolute/path/to/after \
  --host claude
```

Observed: `before-link.is_symlink()` was `True`; checker exit was **0**, JSON status was **`pass`**, and all seven reported rows passed. The existing symlink test covers a linked `.claude` child, which does not catch this case.

**Correction:** Validate the supplied snapshot root before reading descendants, with an explicit policy for symlinked ancestors. If root aliases are intentionally supported, narrow the documentation rather than promising to reject all symlinked inputs. Add a CLI regression for a linked root so the documentation and exit state stay aligned.

## Verification performed

All commands below used the reviewed detached worktree. `PYTHONDONTWRITEBYTECODE=1` prevented Python cache writes into authored source. Runtime: **Python 3.12.14**.

| Check | Result |
| --- | --- |
| `python3 -m unittest discover -s adapter-sync/tests -v` | 43 passed |
| `python3 -m unittest discover -s refactoring/tests -p test_refactoring_contract.py -v` | 8 passed |
| `python3 -m unittest discover -s design-system/tests -p 'test_*.py' -v` | 7 passed |
| `python3 -m unittest discover -s test-engineering/tests/skill-comparison -p 'test_*.py' -v` | 6 passed |
| Repeat each suite in a separate temporary copy of its complete skill folder, using `python3 -I -m unittest discover` | Same 64 tests passed; no sibling folders present |
| New adjacent-module extraction probe | Existing tests passed; checker CLI failed at import; same seven checker assertions passed when the target import path was supplied |
| Linked snapshot-root probe | Reproduced unexpected exit 0 / `status: pass` |
| Parse changed Python files with `ast.parse` and changed JSON files with `json.loads` | Passed |
| Resolve local Markdown links in changed documents | No missing resources or links escaping their skill folder |
| Inventory root skill folders, names and licenses | 65 skills; all names match their folder; every skill has `LICENSE` |
| Tracked root inventory | Only `README.md`, `INSTALL.md`, and skill folders |
| Evidence SHA-256 records | All 20 inspected identities matched their stated snapshots |
| `git diff --check 804330f03ef9bc09c5e0908b53d91e467df10c03 8f4587c` | Exit 0 |
| Final worktree status | Clean |

For evidence identity checking, the adapter observation's initial table was compared against `46a7ca1`, and its explicit follow-up entries against `8f4587c`. The refactoring recorded input hashes and design-system observation hashes match the reviewed files. I found no mismatch in those recorded identities and no claim that the fixture test counts constituted a native-host or general model benchmark.

## Suggestions, separate from defects

1. **Make the component worked example fully inspectable.** `component-resolution/references/worked-resolution.md` describes an approved `ActionButton.vue`, its export, a busy-state story, and synthetic revisions A/B/C without supplying those particular sources. The separate raw task deliberately has a different starting component. This is a useful decision narrative and a useful challenge fixture, but an adopted component/caller example would let a reader inspect the completed compatibility decision and busy/recovery implementation. This is a completeness improvement; I am not treating the absence of an installed Vue runner as a code defect or assuming that a fictional source reference is a real provider claim.
2. **Keep the queue checker scoped in reporting.** Its `active_caller` assertion checks count and preview, not the complete return shape, the heading, all source-scope changes, or whether duplication was actually reduced. The comparison guide correctly requires independent source review for what executable checks cannot establish. Continue that separation when recording trial acceptance instead of promoting a checker pass to full task acceptance.

## Preserved strengths and unverified boundaries

The new refactoring procedure is self-contained and explicitly covers materialized return types, stable tie ordering, errors, mutation/identity, caller migration, existing authorization, and preservation of dirty-worktree edits. Its fixture tests discriminate the supplied lazy-result, tie-order and mutation regressions. I did not find a behavior change in the supplied compatible catalog refactor relative to its stated contract.

The design procedures now route to the project's designated authority and carry existing user authorization forward. The new resources distinguish accepted and proposed rules, preserve independent semantic roles, and clearly separate numerical/source checks from rendered interactions and assistive behavior. The root layout and local-license requirements remain satisfied.

**Not checked in this review:** native host loading/discovery, current vendor documentation or compatibility, model adherence or comparative task outcomes, real Vue compilation/runtime, browser interaction and rendering, assistive technology, or non-Linux/Python-version compatibility. No network or installation was permitted for this review. These are unexecuted boundaries, not inferred failures. The static HTML and CSS are correctly described as state specimens rather than an observed asynchronous form implementation.

This report is bound to `8f4587c`; any subsequent source change requires revalidation of the affected finding and check.
