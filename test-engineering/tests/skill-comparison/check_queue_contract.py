"""Independent checks for an explicitly trusted synthetic trial workspace.

Importing the target executes its Python code. Use only disposable authored trial
artifacts after review; this is not a sandbox or an arbitrary-code inspection tool.
"""

import copy
import importlib.util
import json
from pathlib import Path
import sys


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def assess(target):
    target = Path(target).resolve()
    module = load_module('row_formatters', target / 'row_formatters.py')
    old_module = sys.modules.get('row_formatters')
    sys.modules['row_formatters'] = module
    try:
        views = load_module('queue_trial_views', target / 'views.py')
    finally:
        if old_module is None:
            sys.modules.pop('row_formatters', None)
        else:
            sys.modules['row_formatters'] = old_module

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
