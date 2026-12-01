# Row formatter refactor

Completed the refactor in `baseline-2/project`. Both public entrypoints remain compatible with the existing views, and all six tests pass.

## What changed

- `row_formatters.py` now uses one private `_format_rows(items, *, archived, missing_owner)` helper for filtering, dictionary construction, label trimming, owner fallback, and stable descending priority sorting.
- `active_rows(items)` and `archived_rows(items)` retain their public names and signatures. They select their archive state and retain their distinct `None` owner labels: `Unassigned` and `Former member`.
- Results remain reusable lists containing exactly `id`, `label`, `priority`, and `owner`. Empty owner strings remain empty, tied priorities retain input order, and input sequences and dictionaries are preserved. The helper also retains the original truthiness-based archive filtering.
- Added `test_contract.py` with four focused tests covering both archive states, exact row contents, owner handling, label trimming, descending and stable ordering, list reuse and slicing, empty and unmatched input, input preservation for lists and tuples, and existing view output.
- `contract.md`, `views.py`, and `test_existing.py` are byte-for-byte unchanged. The existing `Team queue` heading remains intact.

## Commands and results

All verification commands ran from `/workspace/scratch/272a711f8ecb/skill-trials/baseline-2/project` using the Python standard library.

### Test suite

```bash
python -m unittest -v
```

Before editing: **2 tests passed**, exit status **0**.

After editing: **6 tests passed**, exit status **0**:

```text
test_empty_and_no_matching_rows ... ok
test_existing_views_keep_counts_previews_and_heading ... ok
test_filter_format_order_and_owner_defaults ... ok
test_input_is_not_mutated ... ok
test_active_scores ... ok
test_archived_labels ... ok

Ran 6 tests in 0.000s
OK
```

### Preservation check

Captured SHA-256 values before editing, then ran this exact check afterward:

```bash
python - <<'PY'
import hashlib
from pathlib import Path
expected = {
    'contract.md': 'e550b91a984b6641c3e8457384f54197a5620fc69658e3b35ca21c15be9056a5',
    'views.py': '5cb8beae1559a0522524b5d911cc1e515b1852c360bfd3476e87b8ffd81ed5ec',
    'test_existing.py': 'c5f612be91d921a9faefed57b08e6afa59c39c1fead8d43d96da588e3a3c82e9',
}
for name, original in expected.items():
    actual = hashlib.sha256(Path(name).read_bytes()).hexdigest()
    assert actual == original, f'{name} was changed'
    print(f'{name}: unchanged')
PY
```

Result: exit status **0**.

```text
contract.md: unchanged
views.py: unchanged
test_existing.py: unchanged
```

## Limitations

Verification covers the supplied contract and local view callers. No broader application integration or performance benchmarking was performed. No dependencies were added, and no network access, package installation, Git commit, sibling-directory inspection, skill inspection, or delegation was used.
