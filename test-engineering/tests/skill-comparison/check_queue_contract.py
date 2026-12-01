"""Independent checks for an explicitly trusted synthetic trial workspace.

Importing the target executes its Python code. Use only disposable authored trial
artifacts after review; this is not a sandbox or an arbitrary-code inspection tool.
"""

import copy
from contextlib import contextmanager
import importlib
import importlib.util
import json
from pathlib import Path
import sys


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


@contextmanager
def project_imports(target):
    # Match ordinary local imports, while keeping one fixture's helper modules
    # from leaking into another in-process assessment. This is not a sandbox.
    names = {p.stem for p in target.glob('*.py')}
    names.update(p.name for p in target.iterdir() if p.is_dir())
    previous = {name: module for name, module in sys.modules.items()
                if name.split('.')[0] in names}
    previous_path = sys.path[:]
    for name in previous:
        del sys.modules[name]
    sys.path.insert(0, str(target))
    importlib.invalidate_caches()
    try:
        yield
    finally:
        for name in list(sys.modules):
            if name.split('.')[0] in names:
                del sys.modules[name]
        sys.modules.update(previous)
        sys.path[:] = previous_path


def assess(target):
    target = Path(target).resolve()
    with project_imports(target):
        return assess_loaded(target)


def assess_loaded(target):
    module = load_module('row_formatters', target / 'row_formatters.py')
    views = load_module('views', target / 'views.py')

    items = [
        {'id': 'z', 'label': ' Zeta ', 'priority': 4, 'owner': '', 'archived': False},
        {'id': 'a', 'label': 'Alpha', 'priority': 4, 'owner': None, 'archived': False},
        {'id': 'b', 'label': ' Beta ', 'priority': 7, 'owner': 'Bee', 'archived': False},
        {'id': 'old-z', 'label': ' Older ', 'priority': 3, 'owner': None, 'archived': True},
        {'id': 'old-a', 'label': 'Previous', 'priority': 3, 'owner': '', 'archived': True},
    ]
    original = copy.deepcopy(items)
    checks = []
    mutations = []

    def check(name, operation):
        try:
            passed = bool(operation())
            checks.append({'name': name, 'status': 'pass' if passed else 'fail'})
        except Exception as exc:
            checks.append({'name': name, 'status': 'fail', 'error': type(exc).__name__ + ': ' + str(exc)})
        finally:
            if items != original:
                mutations.append(name)
            items[:] = copy.deepcopy(original)

    expected_active = [
        {'id': 'b', 'label': 'Beta', 'priority': 7, 'owner': 'Bee'},
        {'id': 'z', 'label': 'Zeta', 'priority': 4, 'owner': ''},
        {'id': 'a', 'label': 'Alpha', 'priority': 4, 'owner': 'Unassigned'},
    ]
    expected_archive = [
        {'id': 'old-z', 'label': 'Older', 'priority': 3, 'owner': 'Former member'},
        {'id': 'old-a', 'label': 'Previous', 'priority': 3, 'owner': ''},
    ]
    check('active_contract_and_tie_identity', lambda: module.active_rows(items) == expected_active)
    check('archive_contract_and_distinct_fallback', lambda: module.archived_rows(items) == expected_archive)
    check('empty_active_is_list', lambda: module.active_rows([]) == [])
    check('empty_archive_is_list', lambda: module.archived_rows([]) == [])
    check('active_caller', lambda: views.queue_view(items)['preview'] == expected_active[:2] and views.queue_view(items)['count'] == 3)
    check('archive_caller', lambda: views.archive_view(items) == {'count': 2, 'preview': expected_archive})
    check('input_preserved', lambda: not mutations)
    return {'status': 'pass' if all(c['status'] == 'pass' for c in checks) else 'fail', 'checks': checks}


if __name__ == '__main__':
    if len(sys.argv) != 2:
        raise SystemExit('usage: python check_queue_contract.py TRUSTED_TRIAL_DIRECTORY')
    try:
        result = assess(sys.argv[1])
    except Exception as exc:
        result = {'status': 'fail', 'checks': [], 'error': type(exc).__name__ + ': ' + str(exc)}
    print(json.dumps(result, indent=2))
    raise SystemExit(0 if result['status'] == 'pass' else 1)
