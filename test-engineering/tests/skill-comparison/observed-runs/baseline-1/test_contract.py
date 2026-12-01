from copy import deepcopy
import unittest

from row_formatters import active_rows, archived_rows
from views import archive_view, queue_view


class ContractTests(unittest.TestCase):
    def setUp(self):
        self.items = [
            {'id': 'active-low', 'label': ' Low ', 'priority': -1,
             'owner': None, 'archived': False},
            {'id': 'archive-first', 'label': '\tFirst\n', 'priority': 4,
             'owner': None, 'archived': True},
            {'id': 'active-first', 'label': '\tFirst\n', 'priority': 4,
             'owner': '', 'archived': False},
            {'id': 'archive-second', 'label': ' Second ', 'priority': 4,
             'owner': '', 'archived': True},
            {'id': 'active-second', 'label': ' Second ', 'priority': 4,
             'owner': 'Pat', 'archived': False},
            {'id': 'archive-low', 'label': '   ', 'priority': -1,
             'owner': 'Lee', 'archived': True},
        ]
        self.active_expected = [
            {'id': 'active-first', 'label': 'First', 'priority': 4, 'owner': ''},
            {'id': 'active-second', 'label': 'Second', 'priority': 4, 'owner': 'Pat'},
            {'id': 'active-low', 'label': 'Low', 'priority': -1, 'owner': 'Unassigned'},
        ]
        self.archive_expected = [
            {'id': 'archive-first', 'label': 'First', 'priority': 4, 'owner': 'Former member'},
            {'id': 'archive-second', 'label': 'Second', 'priority': 4, 'owner': ''},
            {'id': 'archive-low', 'label': '', 'priority': -1, 'owner': 'Lee'},
        ]

    def test_exact_rows_and_stable_descending_order(self):
        for formatter, expected in (
            (active_rows, self.active_expected),
            (archived_rows, self.archive_expected),
        ):
            with self.subTest(formatter=formatter.__name__):
                rows = formatter(self.items)
                self.assertIsInstance(rows, list)
                self.assertEqual(rows, expected)
                self.assertEqual(list(rows), expected)
                self.assertEqual(list(rows), expected)
                self.assertEqual(rows[:2], expected[:2])

    def test_input_is_unchanged_and_output_rows_are_independent(self):
        original = deepcopy(self.items)
        for formatter in (active_rows, archived_rows):
            with self.subTest(formatter=formatter.__name__):
                rows = formatter(self.items)
                self.assertEqual(self.items, original)
                rows[0]['label'] = 'Changed output'
                self.assertEqual(self.items, original)

    def test_empty_and_no_matching_items_return_lists(self):
        for formatter, excluded_state in (
            (active_rows, True),
            (archived_rows, False),
        ):
            for items in ([], [item for item in self.items
                              if item['archived'] == excluded_state]):
                with self.subTest(formatter=formatter.__name__, items=items):
                    rows = formatter(items)
                    self.assertIsInstance(rows, list)
                    self.assertEqual(rows, [])

    def test_existing_views(self):
        self.assertEqual(queue_view(self.items), {
            'heading': 'Team queue',
            'count': 3,
            'preview': self.active_expected[:2],
        })
        self.assertEqual(archive_view(self.items), {
            'count': 3,
            'preview': self.archive_expected[:2],
        })


if __name__ == '__main__':
    unittest.main()
