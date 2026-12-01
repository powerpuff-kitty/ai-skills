import copy
import unittest

from row_formatters import active_rows, archived_rows
from views import archive_view, queue_view


class ContractTests(unittest.TestCase):
    def setUp(self):
        self.items = [
            {'id': 'active-low', 'label': '\t Active low \n', 'priority': -1, 'owner': ' J ', 'archived': False},
            {'id': 'archived-low', 'label': '\t Archived low \n', 'priority': -1, 'owner': ' K ', 'archived': True},
            {'id': 'active-z', 'label': ' Active first ', 'priority': 2, 'owner': None, 'archived': False},
            {'id': 'archived-z', 'label': ' Archived first ', 'priority': 2, 'owner': None, 'archived': True},
            {'id': 'active-a', 'label': ' \t ', 'priority': 2, 'owner': '', 'archived': False},
            {'id': 'archived-a', 'label': ' \t ', 'priority': 2, 'owner': '', 'archived': True},
        ]
        self.active_expected = [
            {'id': 'active-z', 'label': 'Active first', 'priority': 2, 'owner': 'Unassigned'},
            {'id': 'active-a', 'label': '', 'priority': 2, 'owner': ''},
            {'id': 'active-low', 'label': 'Active low', 'priority': -1, 'owner': ' J '},
        ]
        self.archived_expected = [
            {'id': 'archived-z', 'label': 'Archived first', 'priority': 2, 'owner': 'Former member'},
            {'id': 'archived-a', 'label': '', 'priority': 2, 'owner': ''},
            {'id': 'archived-low', 'label': 'Archived low', 'priority': -1, 'owner': ' K '},
        ]

    def test_row_values_order_and_reusable_lists(self):
        for formatter, expected in (
            (active_rows, self.active_expected),
            (archived_rows, self.archived_expected),
        ):
            with self.subTest(formatter=formatter.__name__):
                rows = formatter(self.items)
                self.assertIsInstance(rows, list)
                self.assertEqual(rows, expected)
                self.assertEqual(len(rows), 3)
                self.assertEqual(rows[:2], expected[:2])
                self.assertEqual(list(rows), expected)
                self.assertEqual(list(rows), expected)

    def test_input_sequence_and_dictionaries_are_unchanged(self):
        for sequence_type in (list, tuple):
            for formatter in (active_rows, archived_rows):
                with self.subTest(sequence=sequence_type.__name__, formatter=formatter.__name__):
                    items = sequence_type(copy.deepcopy(self.items))
                    before = copy.deepcopy(items)
                    formatter(items)
                    self.assertEqual(items, before)

    def test_empty_and_nonmatching_inputs(self):
        for formatter, matching_state in ((active_rows, False), (archived_rows, True)):
            with self.subTest(formatter=formatter.__name__):
                self.assertEqual(formatter([]), [])
                self.assertEqual(formatter(()), [])
                nonmatching = [item for item in self.items if item['archived'] != matching_state]
                self.assertEqual(formatter(nonmatching), [])

    def test_existing_views_keep_counts_previews_and_local_heading(self):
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
