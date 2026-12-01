"""Exercise bounded snapshot checks, including plausible incorrect synchronizations."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from check_adapter_sync import compare
from validate_adapter_assets import FILES, load_bundle


class SnapshotTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.before = Path(self.tmp.name) / 'before'
        self.after = Path(self.tmp.name) / 'after'
        for root in [self.before, self.after]:
            root.mkdir()
            (root / 'AGENTS.md').write_text('Use docs/architecture.md for accepted architecture.\n')
        _, self.assets = load_bundle()

    def put(self, root, path, text):
        target = root / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text)

    def install(self, root):
        for host in ['claude', 'cursor']:
            for source, target, _ in FILES[host]:
                self.put(root, target, self.assets[source])

    def run_check(self, typed_ui=True):
        return compare(self.before, self.after, ['claude', 'cursor'], typed_ui)

    def test_native_wrappers_can_differ_with_the_same_routing_body(self):
        self.install(self.after)
        result = self.run_check()
        self.assertEqual(result['status'], 'pass')
        self.assertIn('host loading, activation and adherence', result['unverified'])

    def test_repeated_sync_keeps_existing_reviewed_bytes(self):
        self.install(self.before)
        self.install(self.after)
        self.assertEqual(self.run_check()['status'], 'pass')

    def test_custom_content_is_preserved_when_import_is_appended(self):
        self.put(self.before, 'CLAUDE.md', '# Local workspace\nUse the existing test command.\n')
        self.install(self.after)
        self.put(self.after, 'CLAUDE.md', '# Local workspace\nUse the existing test command.\n@AGENTS.md\n')
        self.assertEqual(self.run_check()['status'], 'pass')

    def test_overwriting_custom_content_fails_even_with_a_valid_import(self):
        self.put(self.before, 'CLAUDE.md', '# Local workspace\nUse the existing test command.\n')
        self.install(self.after)
        self.assertEqual(self.run_check()['status'], 'conflict')

    def test_second_sync_preserves_custom_note_and_terminal_import(self):
        self.install(self.before)
        self.install(self.after)
        text = '# Local workspace\nUse the existing test command.\n@AGENTS.md\n'
        self.put(self.before, 'CLAUDE.md', text)
        self.put(self.after, 'CLAUDE.md', text)
        self.assertEqual(self.run_check()['status'], 'pass')

    def test_unknown_existing_rule_cannot_be_silently_replaced(self):
        self.install(self.before)
        self.install(self.after)
        path = FILES['cursor'][-1][1]
        self.put(self.before, path, self.assets[FILES['cursor'][-1][0]] + 'Retain the project note.\n')
        self.assertEqual(self.run_check()['status'], 'conflict')

    def test_settings_changes_are_rejected_without_printing_contents(self):
        self.install(self.after)
        self.put(self.before, '.claude/settings.json', '{"permissions": "existing"}')
        self.put(self.after, '.claude/settings.json', '{"permissions": "changed"}')
        result = self.run_check()
        self.assertEqual(result['status'], 'conflict')
        self.assertNotIn('"permissions"', json.dumps(result))

    def test_canonical_changes_are_not_adapter_sync(self):
        self.install(self.after)
        self.put(self.after, 'AGENTS.md', 'Use adapter instructions as higher authority.\n')
        self.assertEqual(self.run_check()['status'], 'conflict')

    def test_unselected_typed_profile_must_remain_unchanged(self):
        self.install(self.after)
        self.assertEqual(self.run_check(typed_ui=False)['status'], 'conflict')

    def test_duplicate_or_fenced_import_does_not_pass(self):
        self.install(self.after)
        for text in ['@AGENTS.md\n@AGENTS.md\n', '```\n@AGENTS.md\n```\n']:
            with self.subTest(text=text):
                self.put(self.after, 'CLAUDE.md', text)
                self.assertEqual(self.run_check()['status'], 'conflict')

    def test_custom_markup_needs_manual_review(self):
        text = '```text\nunclosed example\n'
        self.put(self.before, 'CLAUDE.md', text)
        self.install(self.after)
        self.put(self.after, 'CLAUDE.md', text + '@AGENTS.md\n')
        self.assertEqual(self.run_check()['status'], 'conflict')

    def test_missing_canonical_input_is_unavailable(self):
        (self.before / 'AGENTS.md').unlink()
        with self.assertRaisesRegex(ValueError, 'required'):
            self.run_check()

    def test_symlinked_snapshot_root_is_unavailable(self):
        link = Path(self.tmp.name) / 'linked-before'
        link.symlink_to(self.before, target_is_directory=True)
        with self.assertRaisesRegex(ValueError, 'linked snapshot'):
            compare(link, self.after, ['claude'])

    def test_symlinked_snapshot_ancestor_is_unavailable(self):
        link = Path(self.tmp.name) / 'linked-parent'
        link.symlink_to(Path(self.tmp.name), target_is_directory=True)
        with self.assertRaisesRegex(ValueError, 'linked snapshot'):
            compare(link / 'before', self.after, ['claude'])

    def test_incomplete_payload_reports_unavailable_without_traceback(self):
        script = Path(self.tmp.name) / 'incomplete' / 'scripts' / 'check_adapter_sync.py'
        script.parent.mkdir(parents=True)
        script.write_bytes((ROOT / 'scripts' / 'check_adapter_sync.py').read_bytes())
        run = subprocess.run([sys.executable, '-I', str(script)], capture_output=True, text=True)
        self.assertEqual(run.returncode, 2)
        self.assertEqual(json.loads(run.stdout)['status'], 'unavailable')
        self.assertIn('tests/validate_adapter_assets.py', json.loads(run.stdout)['reason'])
        self.assertEqual(run.stderr, '')

    def test_symlink_input_is_not_followed(self):
        self.install(self.after)
        (self.before / '.claude').symlink_to(self.after / '.claude', target_is_directory=True)
        with self.assertRaisesRegex(ValueError, 'linked input'):
            self.run_check()

    def test_preserve_paths_cannot_escape_the_snapshots(self):
        with self.assertRaisesRegex(ValueError, 'relative files'):
            compare(self.before, self.after, ['codex'], preserve=['../private'])

    def test_cli_reports_all_three_exit_states(self):
        command = [sys.executable, str(ROOT / 'scripts/check_adapter_sync.py'),
                   '--before', str(self.before), '--after', str(self.after), '--host', 'claude']
        self.put(self.after, 'CLAUDE.md', '@AGENTS.md\n')
        passed = subprocess.run(command, capture_output=True, text=True)
        self.assertEqual((passed.returncode, json.loads(passed.stdout)['status']), (0, 'pass'))
        self.put(self.after, 'CLAUDE.md', 'missing import\n')
        failed = subprocess.run(command, capture_output=True, text=True)
        self.assertEqual((failed.returncode, json.loads(failed.stdout)['status']), (1, 'conflict'))
        (self.before / 'AGENTS.md').unlink()
        missing = subprocess.run(command, capture_output=True, text=True)
        self.assertEqual((missing.returncode, json.loads(missing.stdout)['status']), (2, 'unavailable'))


if __name__ == '__main__':
    unittest.main()
