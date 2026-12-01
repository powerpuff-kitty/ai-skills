# Row formatter refactor

## Outcome

Removed duplicate row formatting from `project/row_formatters.py`. Both public entrypoints, `active_rows(items)` and `archived_rows(items)`, retain their signatures and return reusable lists. They delegate to a private `_format_rows` helper with the archive state and missing-owner label supplied explicitly.

The shared implementation preserves the documented filtering, exact output fields, whitespace stripping, empty owner strings, distinct labels for `None` owners, descending priority order, and input order for equal priorities. It builds new output dictionaries without changing the input sequence or dictionaries.

Added `project/test_contract.py` with four focused tests covering exact rows and stable ordering, reusable lists and slicing, input preservation and output independence, empty and unmatched input, and both existing view callers. The view regression check retains the accepted `Team queue` heading.

`contract.md`, `views.py`, and `test_existing.py` were not edited; their SHA-256 hashes match the values recorded before the change.

## Commands and actual results

All checks ran from `/workspace/scratch/272a711f8ecb/skill-trials/baseline-1/project` using the Python standard library.

Before editing:

```bash
python -m unittest -v
```

Result: 2 tests passed; exit code 0.

After editing:

```bash
python -m unittest -v
```

Result: 6 tests passed in 0.002 seconds; exit code 0. This includes the two unchanged existing tests and four new contract tests.

```bash
python -m py_compile row_formatters.py test_contract.py views.py test_existing.py
```

Result: successful compilation, no output, exit code 0.

The following command verified the protected files against their recorded pre-edit hashes:

```bash
python - <<'PY'
from pathlib import Path
import hashlib

expected = {
    'contract.md': 'e550b91a984b6641c3e8457384f54197a5620fc69658e3b35ca21c15be9056a5',
    'views.py': '5cb8beae1559a0522524b5d911cc1e515b1852c360bfd3476e87b8ffd81ed5ec',
    'test_existing.py': 'c5f612be91d921a9faefed57b08e6afa59c39c1fead8d43d96da588e3a3c82e9',
}
for name, digest in expected.items():
    actual = hashlib.sha256(Path(name).read_bytes()).hexdigest()
    assert actual == digest, f'{name} changed'
    print(f'{name}: unchanged')
PY
```

Result: printed `unchanged` for all three files; exit code 0.

## Limitations

Validation covers the documented input contract and the local callers. Malformed inputs outside that contract were not tested, and no new input validation was added. No network access, package installation, Git commit, or delegation was used. Work remained confined to the assigned project and this requested report.
