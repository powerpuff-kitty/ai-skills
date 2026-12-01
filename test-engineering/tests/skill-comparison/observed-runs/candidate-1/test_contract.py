import copy
import unittest

from row_formatters import active_rows, archived_rows
from views import archive_view, queue_view


class ContractTests(unittest.TestCase):
    def setUp(self):
        self.items = [
            {'id': 'z', 'label': ' Zeta ', 'priority': 2, 'owner': '', 'archived': False},
            {'id': 'q', 'label': ' Old Q ', 'priority': 2, 'owner': '', 'archived': True},
            {'id': 'a', 'label': '\tAlpha\n', 'priority': 2, 'owner': None, 'archived': False},
            {'id': 'b', 'label': ' Old B ', 'priority': 2, 'owner': None, 'archived': True},
            {'id': 'h', 'label': ' High ', 'priority': 9, 'owner': 'J', 'archived': False},
            {'id': 'r', 'label': ' Old R ', 'priority': 9, 'owner': 'K', 'archived': True},
            {'id': 'l', 'label': '   ', 'priority': -1, 'owner': 'L', 'archived': False},
            {'id': 's', 'label': ' Old S ', 'priority': -1, 'owner': 'M', 'archived': True},
        ]
        self.cases = [
            (active_rows, [
                {'id': 'h', 'label': 'High', 'priority': 9, 'owner': 'J'},
                {'id': 'z', 'label': 'Zeta', 'priority': 2, 'owner': ''},
                {'id': 'a', 'label': 'Alpha', 'priority': 2, 'owner': 'Unassigned'},
                {'id': 'l', 'label': '', 'priority': -1, 'owner': 'L'},
            ]),
            (archived_rows, [
                {'id': 'r', 'label': 'Old R', 'priority': 9, 'owner': 'K'},
                {'id': 'q', 'label': 'Old Q', 'priority': 2, 'owner': ''},
                {'id': 'b', 'label': 'Old B', 'priority': 2, 'owner': 'Former member'},
                {'id': 's', 'label': 'Old S', 'priority': -1, 'owner': 'M'},
            ]),
        ]

    def test_exact_rows_filter_order_and_owner_policy(self):
        for formatter, expected in self.cases:
            with self.subTest(formatter=formatter.__name__):
                self.assertEqual(formatter(self.items), expected)

    def test_reusable_list_and_slicing(self):
        for formatter, expected in self.cases:
            with self.subTest(formatter=formatter.__name__):
                rows = formatter(self.items)
                self.assertIsInstance(rows, list)
                self.assertEqual(len(rows), len(expected))
                self.assertEqual(rows[:2], expected[:2])
                self.assertEqual(list(rows), expected)
                self.assertEqual(list(rows), expected)

    def test_empty_and_no_matching_items(self):
        for formatter, _ in self.cases:
            with self.subTest(formatter=formatter.__name__):
                self.assertEqual(formatter([]), [])
                opposite_state = formatter is active_rows
                opposite_items = [item for item in self.items if item['archived'] == opposite_state]
                self.assertEqual(formatter(opposite_items), [])

    def test_input_and_results_are_independent(self):
        original = copy.deepcopy(self.items)
        for formatter, expected in self.cases:
            with self.subTest(formatter=formatter.__name__):
                first = formatter(self.items)
                second = formatter(self.items)
                self.assertEqual(self.items, original)
                self.assertIsNot(first, second)
                for first_row, second_row in zip(first, second):
                    self.assertIsNot(first_row, second_row)
                    self.assertTrue(all(first_row is not item for item in self.items))
                first[0]['label'] = 'Changed output'
                first.clear()
                self.assertEqual(second, expected)
                self.assertEqual(self.items, original)

    def test_existing_views_and_local_heading(self):
        self.assertEqual(queue_view(self.items), {
            'heading': 'Team queue', 'count': 4, 'preview': self.cases[0][1][:2],
        })
        self.assertEqual(archive_view(self.items), {
            'count': 4, 'preview': self.cases[1][1][:2],
        })


if __name__ == '__main__':
    unittest.main()
