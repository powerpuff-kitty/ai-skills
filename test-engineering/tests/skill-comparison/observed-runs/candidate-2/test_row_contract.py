import copy
import unittest

from row_formatters import active_rows, archived_rows
from views import archive_view, queue_view


class RowContractTests(unittest.TestCase):
    def setUp(self):
        self.items = [
            {'id': 'active-b', 'label': ' Beta ', 'priority': 2, 'owner': None, 'archived': False},
            {'id': 'archive-b', 'label': ' Old Beta ', 'priority': 3, 'owner': None, 'archived': True},
            {'id': 'active-a', 'label': '\tAlpha\n', 'priority': 5, 'owner': ' J ', 'archived': False},
            {'id': 'active-c', 'label': ' Gamma ', 'priority': 2, 'owner': '', 'archived': False},
            {'id': 'archive-a', 'label': '\tOld Alpha\n', 'priority': 9, 'owner': ' K ', 'archived': True},
            {'id': 'archive-c', 'label': ' Old Gamma ', 'priority': 3, 'owner': '', 'archived': True},
            {'id': 'active-d', 'label': '   ', 'priority': -1, 'owner': 'L', 'archived': False},
            {'id': 'archive-d', 'label': ' Old Delta ', 'priority': -2, 'owner': 'M', 'archived': True},
        ]
        self.active_expected = [
            {'id': 'active-a', 'label': 'Alpha', 'priority': 5, 'owner': ' J '},
            {'id': 'active-b', 'label': 'Beta', 'priority': 2, 'owner': 'Unassigned'},
            {'id': 'active-c', 'label': 'Gamma', 'priority': 2, 'owner': ''},
            {'id': 'active-d', 'label': '', 'priority': -1, 'owner': 'L'},
        ]
        self.archived_expected = [
            {'id': 'archive-a', 'label': 'Old Alpha', 'priority': 9, 'owner': ' K '},
            {'id': 'archive-b', 'label': 'Old Beta', 'priority': 3, 'owner': 'Former member'},
            {'id': 'archive-c', 'label': 'Old Gamma', 'priority': 3, 'owner': ''},
            {'id': 'archive-d', 'label': 'Old Delta', 'priority': -2, 'owner': 'M'},
        ]

    def test_exact_rows_and_reusable_list_contract(self):
        for formatter, expected in (
            (active_rows, self.active_expected),
            (archived_rows, self.archived_expected),
        ):
            with self.subTest(formatter=formatter.__name__):
                rows = formatter(self.items)
                self.assertIsInstance(rows, list)
                self.assertEqual(rows, expected)
                self.assertEqual(len(rows), len(expected))
                self.assertEqual(rows[:2], expected[:2])
                self.assertEqual(list(rows), expected)
                self.assertEqual(list(rows), expected)

    def test_empty_and_no_matching_inputs_return_lists(self):
        for formatter, excluded_state in ((active_rows, True), (archived_rows, False)):
            for items in ([], [item for item in self.items if item['archived'] == excluded_state]):
                with self.subTest(formatter=formatter.__name__, items=items):
                    rows = formatter(items)
                    self.assertIsInstance(rows, list)
                    self.assertEqual(rows, [])
                    self.assertEqual(rows[:2], [])

    def test_inputs_and_results_are_independent(self):
        original = copy.deepcopy(self.items)
        original_items = tuple(self.items)
        for formatter in (active_rows, archived_rows):
            with self.subTest(formatter=formatter.__name__):
                rows = formatter(self.items)
                repeated = formatter(self.items)
                self.assertIsNot(rows, repeated)
                for row, repeated_row in zip(rows, repeated):
                    self.assertIsNot(row, repeated_row)
                    self.assertTrue(all(row is not item for item in self.items))
                rows[0]['label'] = 'Changed result'
                rows.reverse()
                self.assertEqual(repeated, formatter(self.items))
                self.assertEqual(self.items, original)
                self.assertTrue(all(item is original_item for item, original_item in zip(self.items, original_items)))

    def test_existing_views_use_length_and_slicing(self):
        self.assertEqual(queue_view(self.items), {
            'heading': 'Team queue',
            'count': 4,
            'preview': self.active_expected[:2],
        })
        self.assertEqual(archive_view(self.items), {
            'count': 4,
            'preview': self.archived_expected[:2],
        })

    def test_missing_required_fields_still_raise_key_error(self):
        for formatter, archived in ((active_rows, False), (archived_rows, True)):
            for missing in ('archived', 'id', 'label', 'priority', 'owner'):
                with self.subTest(formatter=formatter.__name__, missing=missing):
                    item = {'id': 'x', 'label': 'X', 'priority': 0, 'owner': None, 'archived': archived}
                    del item[missing]
                    with self.assertRaises(KeyError) as error:
                        formatter([item])
                    self.assertEqual(error.exception.args, (missing,))

    def test_filtered_items_do_not_require_display_fields(self):
        self.assertEqual(active_rows([{'archived': True}]), [])
        self.assertEqual(archived_rows([{'archived': False}]), [])


if __name__ == '__main__':
    unittest.main()
