import copy
import unittest

from row_formatters import active_rows, archived_rows
from views import archive_view, queue_view


class RowContractTests(unittest.TestCase):
    def setUp(self):
        self.items = [
            {'id': 'a-low', 'label': ' Low ', 'priority': -1, 'owner': 'J', 'archived': False},
            {'id': 'h-first', 'label': '\tFormer\n', 'priority': 3, 'owner': None, 'archived': True},
            {'id': 'a-first', 'label': '\tActive\n', 'priority': 3, 'owner': None, 'archived': False},
            {'id': 'h-second', 'label': ' \t ', 'priority': 3, 'owner': '', 'archived': True},
            {'id': 'a-second', 'label': ' Second ', 'priority': 3, 'owner': '', 'archived': False},
            {'id': 'h-high', 'label': ' High ', 'priority': 9, 'owner': 'K', 'archived': True},
        ]
        self.active_expected = [
            {'id': 'a-first', 'label': 'Active', 'priority': 3, 'owner': 'Unassigned'},
            {'id': 'a-second', 'label': 'Second', 'priority': 3, 'owner': ''},
            {'id': 'a-low', 'label': 'Low', 'priority': -1, 'owner': 'J'},
        ]
        self.archived_expected = [
            {'id': 'h-high', 'label': 'High', 'priority': 9, 'owner': 'K'},
            {'id': 'h-first', 'label': 'Former', 'priority': 3, 'owner': 'Former member'},
            {'id': 'h-second', 'label': '', 'priority': 3, 'owner': ''},
        ]

    def test_exact_rows_filter_format_and_stable_priority_order(self):
        for formatter, expected in (
            (active_rows, self.active_expected),
            (archived_rows, self.archived_expected),
        ):
            with self.subTest(formatter=formatter.__name__):
                self.assertEqual(formatter(self.items), expected)

    def test_reusable_independent_lists_preserve_input(self):
        for formatter in (active_rows, archived_rows):
            with self.subTest(formatter=formatter.__name__):
                before = copy.deepcopy(self.items)
                original_items = self.items[:]
                rows = formatter(self.items)
                again = formatter(self.items)
                self.assertIsInstance(rows, list)
                self.assertEqual(rows, again)
                self.assertIsNot(rows, again)
                self.assertIsNot(rows[0], again[0])
                rows[0]['label'] = 'Changed output'
                rows.pop()
                self.assertEqual(self.items, before)
                for item, original in zip(self.items, original_items):
                    self.assertIs(item, original)

    def test_empty_input_returns_lists(self):
        for formatter in (active_rows, archived_rows):
            with self.subTest(formatter=formatter.__name__):
                rows = formatter([])
                self.assertIsInstance(rows, list)
                self.assertEqual(rows, [])

    def test_existing_views_keep_counts_previews_and_heading(self):
        self.assertEqual(queue_view(self.items), {
            'heading': 'Team queue',
            'count': 3,
            'preview': self.active_expected[:2],
        })
        self.assertEqual(archive_view(self.items), {
            'count': 3,
            'preview': self.archived_expected[:2],
        })


if __name__ == '__main__':
    unittest.main()
