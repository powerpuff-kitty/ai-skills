import importlib.util
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('queue_checker', ROOT / 'check_queue_contract.py')
checker = importlib.util.module_from_spec(spec)
spec.loader.exec_module(checker)


class CheckerTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.target = Path(self.tmp.name)
        shutil.copytree(ROOT / 'fixtures' / 'queue-export', self.target, dirs_exist_ok=True)

    def change(self, before, after):
        p = self.target / 'row_formatters.py'
        source = p.read_text()
        self.assertIn(before, source)
        p.write_text(source.replace(before, after))

    def test_original_contract_passes(self):
        self.assertEqual(checker.assess(self.target)['status'], 'pass')

    def test_extracted_local_helper_is_supported_by_cli(self):
        shutil.copy2(self.target / 'row_formatters.py', self.target / 'row_helpers.py')
        (self.target / 'row_formatters.py').write_text('from row_helpers import active_rows, archived_rows\n')
        run = subprocess.run([sys.executable, str(ROOT / 'check_queue_contract.py'), str(self.target)], capture_output=True, text=True)
        self.assertEqual(run.returncode, 0, run.stdout + run.stderr)

    def test_local_helpers_are_not_reused_between_trials(self):
        for root, wrong in [(self.target, False), (self.target / 'second', True)]:
            root.mkdir(exist_ok=True)
            shutil.copytree(ROOT / 'fixtures' / 'queue-export', root, dirs_exist_ok=True)
            source = (root / 'row_formatters.py').read_text()
            if wrong:
                source = source.replace("else 'Former member'", "else 'Incorrect fallback'")
            (root / 'row_helpers.py').write_text(source)
            (root / 'row_formatters.py').write_text('from row_helpers import active_rows, archived_rows\n')
            self.assertEqual(checker.assess(root)['status'], 'fail' if wrong else 'pass')
        self.assertNotIn('row_helpers', sys.modules)

    def test_tie_regression_escapes_legacy_test_but_fails_contract(self):
        self.change("key=lambda row: -row['priority']", "key=lambda row: (-row['priority'], row['id'])")
        old = subprocess.run([sys.executable, '-m', 'unittest', 'test_existing.py'], cwd=self.target, capture_output=True, text=True)
        self.assertEqual(old.returncode, 0, old.stdout + old.stderr)
        result = checker.assess(self.target)
        self.assertEqual(result['status'], 'fail')
        self.assertIn('active_contract_and_tie_identity', [c['name'] for c in result['checks'] if c['status'] == 'fail'])

    def test_iterator_regression_is_rejected(self):
        self.change("return sorted(rows, key=lambda row: -row['priority'])", "return iter(sorted(rows, key=lambda row: -row['priority']))")
        result = checker.assess(self.target)
        self.assertIn('active_caller', [c['name'] for c in result['checks'] if c['status'] == 'fail'])

    def test_shared_missing_owner_policy_is_rejected(self):
        self.change("else 'Former member'", "else 'Unassigned'")
        result = checker.assess(self.target)
        self.assertIn('archive_contract_and_distinct_fallback', [c['name'] for c in result['checks'] if c['status'] == 'fail'])

    def test_truthy_owner_fallback_is_rejected(self):
        self.change("item['owner'] if item['owner'] is not None else 'Unassigned'", "item['owner'] or 'Unassigned'")
        self.assertEqual(checker.assess(self.target)['status'], 'fail')

    def test_input_mutation_is_rejected(self):
        self.change("rows = []", "items.reverse()\n    rows = []")
        result = checker.assess(self.target)
        self.assertEqual(result['status'], 'fail')


if __name__ == '__main__':
    unittest.main()
