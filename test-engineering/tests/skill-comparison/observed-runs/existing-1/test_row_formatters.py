import copy
import unittest

from row_formatters import active_rows, archived_rows
from views import archive_view, queue_view


class RowFormatterContractTests(unittest.TestCase):
    def test_filter_format_and_stable_priority_order(self):
        for formatter, archived, default_owner in [
            (active_rows, False, 'Unassigned'),
            (archived_rows, True, 'Former member'),
        ]:
            with self.subTest(formatter=formatter.__name__):
                items = [
                    {'id': 'low', 'label': ' Low ', 'priority': -2, 'owner': 'J', 'archived': archived},
                    {'id': 'tie-b', 'label': '\t Beta\n', 'priority': 5, 'owner': None, 'archived': archived},
                    {'id': 'other', 'label': 'Other', 'priority': 99, 'owner': None, 'archived': not archived},
                    {'id': 'tie-a', 'label': '  ', 'priority': 5, 'owner': '', 'archived': archived},
                ]
                self.assertEqual(formatter(items), [
                    {'id': 'tie-b', 'label': 'Beta', 'priority': 5, 'owner': default_owner},
                    {'id': 'tie-a', 'label': '', 'priority': 5, 'owner': ''},
                    {'id': 'low', 'label': 'Low', 'priority': -2, 'owner': 'J'},
                ])

    def test_empty_input_returns_a_list(self):
        for formatter in (active_rows, archived_rows):
            with self.subTest(formatter=formatter.__name__):
                rows = formatter([])
                self.assertIsInstance(rows, list)
                self.assertEqual(rows, [])

    def test_results_are_reusable_without_mutating_inputs(self):
        for formatter, archived in [(active_rows, False), (archived_rows, True)]:
            for sequence_type in (list, tuple):
                with self.subTest(formatter=formatter.__name__, sequence=sequence_type.__name__):
                    items = sequence_type([
                        {'id': 'low', 'label': ' Low ', 'priority': 1, 'owner': None, 'archived': archived},
                        {'id': 'high', 'label': ' High ', 'priority': 3, 'owner': '', 'archived': archived},
                    ])
                    original = copy.deepcopy(items)
                    rows = formatter(items)
                    self.assertIsInstance(rows, list)
                    self.assertEqual(len(rows), 2)
                    self.assertEqual([row['id'] for row in rows], ['high', 'low'])
                    self.assertEqual([row['id'] for row in rows], ['high', 'low'])
                    self.assertEqual(rows[:1], [rows[0]])
                    self.assertEqual(items, original)
                    rows[0]['label'] = 'Changed result'
                    self.assertEqual(items, original)

    def test_existing_views_keep_counts_previews_and_local_heading(self):
        items = [
            {'id': 'active-low', 'label': ' Low ', 'priority': 1, 'owner': 'J', 'archived': False},
            {'id': 'archive-low', 'label': ' Low ', 'priority': 1, 'owner': 'J', 'archived': True},
            {'id': 'active-high', 'label': ' High ', 'priority': 3, 'owner': None, 'archived': False},
            {'id': 'archive-high', 'label': ' High ', 'priority': 3, 'owner': None, 'archived': True},
            {'id': 'active-mid', 'label': ' Middle ', 'priority': 2, 'owner': '', 'archived': False},
            {'id': 'archive-mid', 'label': ' Middle ', 'priority': 2, 'owner': '', 'archived': True},
        ]
        self.assertEqual(queue_view(items), {
            'heading': 'Team queue',
            'count': 3,
            'preview': [
                {'id': 'active-high', 'label': 'High', 'priority': 3, 'owner': 'Unassigned'},
                {'id': 'active-mid', 'label': 'Middle', 'priority': 2, 'owner': ''},
            ],
        })
        self.assertEqual(archive_view(items), {
            'count': 3,
            'preview': [
                {'id': 'archive-high', 'label': 'High', 'priority': 3, 'owner': 'Former member'},
                {'id': 'archive-mid', 'label': 'Middle', 'priority': 2, 'owner': ''},
            ],
        })


if __name__ == '__main__':
    unittest.main()
