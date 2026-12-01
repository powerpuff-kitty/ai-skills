import copy
import unittest

from row_formatters import active_rows, archived_rows
from views import archive_view, queue_view


class RowFormatterContractTests(unittest.TestCase):
    def setUp(self):
        self.items = [
            {'id': 'a-low', 'label': ' Low ', 'priority': -1, 'owner': None, 'archived': False},
            {'id': 'r-first', 'label': '\tFirst\n', 'priority': 5, 'owner': '', 'archived': True},
            {'id': 'a-first', 'label': '\tFirst\n', 'priority': 5, 'owner': '', 'archived': False},
            {'id': 'a-second', 'label': ' Second ', 'priority': 5, 'owner': ' Member ', 'archived': False},
            {'id': 'r-low', 'label': ' Low ', 'priority': -1, 'owner': None, 'archived': True},
            {'id': 'r-second', 'label': ' Second ', 'priority': 5, 'owner': ' Member ', 'archived': True},
        ]

    def test_exact_rows_and_stable_descending_order(self):
        cases = [
            (active_rows, [
                {'id': 'a-first', 'label': 'First', 'priority': 5, 'owner': ''},
                {'id': 'a-second', 'label': 'Second', 'priority': 5, 'owner': ' Member '},
                {'id': 'a-low', 'label': 'Low', 'priority': -1, 'owner': 'Unassigned'},
            ]),
            (archived_rows, [
                {'id': 'r-first', 'label': 'First', 'priority': 5, 'owner': ''},
                {'id': 'r-second', 'label': 'Second', 'priority': 5, 'owner': ' Member '},
                {'id': 'r-low', 'label': 'Low', 'priority': -1, 'owner': 'Former member'},
            ]),
        ]
        for formatter, expected in cases:
            with self.subTest(formatter=formatter.__name__):
                rows = formatter(self.items)
                self.assertIsInstance(rows, list)
                self.assertEqual(list(rows), expected)
                self.assertEqual(list(rows), expected)

    def test_input_is_unchanged_and_output_rows_are_independent(self):
        original = copy.deepcopy(self.items)
        for formatter in (active_rows, archived_rows):
            for items in (self.items, tuple(self.items)):
                with self.subTest(formatter=formatter.__name__, sequence=type(items).__name__):
                    rows = formatter(items)
                    self.assertEqual(self.items, original)
                    rows[0]['label'] = 'Changed output'
                    self.assertEqual(self.items, original)

    def test_empty_and_fully_filtered_inputs_return_empty_lists(self):
        for formatter, archived in ((active_rows, True), (archived_rows, False)):
            with self.subTest(formatter=formatter.__name__):
                self.assertEqual(formatter([]), [])
                self.assertEqual(formatter([item for item in self.items if item['archived'] == archived]), [])

    def test_views_keep_count_slicing_and_existing_heading(self):
        queue = queue_view(self.items)
        archive = archive_view(self.items)
        self.assertEqual(queue['heading'], 'Team queue')
        self.assertEqual(queue['count'], 3)
        self.assertEqual([row['id'] for row in queue['preview']], ['a-first', 'a-second'])
        self.assertEqual(archive['count'], 3)
        self.assertEqual([row['id'] for row in archive['preview']], ['r-first', 'r-second'])


if __name__ == '__main__':
    unittest.main()
