import copy
import unittest

from row_formatters import active_rows, archived_rows
from views import archive_view, queue_view


class ContractTests(unittest.TestCase):
    def test_filter_format_order_and_owner_defaults(self):
        for formatter, archived, fallback in (
            (active_rows, False, 'Unassigned'),
            (archived_rows, True, 'Former member'),
        ):
            with self.subTest(formatter=formatter.__name__):
                items = [
                    {'id': 'first', 'label': ' First ', 'priority': 2,
                     'owner': None, 'archived': archived, 'extra': 'omit'},
                    {'id': 'other', 'label': 'Other', 'priority': 100,
                     'owner': 'O', 'archived': not archived},
                    {'id': 'low', 'label': '\tLow\n', 'priority': -1,
                     'owner': 'L', 'archived': archived},
                    {'id': 'second', 'label': ' Second ', 'priority': 2,
                     'owner': ' Owner ', 'archived': archived},
                    {'id': 'high', 'label': '   ', 'priority': 5,
                     'owner': '', 'archived': archived},
                ]
                expected = [
                    {'id': 'high', 'label': '', 'priority': 5, 'owner': ''},
                    {'id': 'first', 'label': 'First', 'priority': 2,
                     'owner': fallback},
                    {'id': 'second', 'label': 'Second', 'priority': 2,
                     'owner': ' Owner '},
                    {'id': 'low', 'label': 'Low', 'priority': -1, 'owner': 'L'},
                ]
                rows = formatter(items)
                self.assertIsInstance(rows, list)
                self.assertEqual(rows, expected)
                self.assertEqual(list(rows), expected)
                self.assertEqual(list(rows), expected)
                self.assertEqual(len(rows), 4)
                self.assertEqual(rows[:2], expected[:2])

    def test_empty_and_no_matching_rows(self):
        for formatter, excluded_state in (
            (active_rows, True),
            (archived_rows, False),
        ):
            with self.subTest(formatter=formatter.__name__):
                self.assertEqual(formatter([]), [])
                self.assertEqual(formatter([
                    {'id': 'excluded', 'label': 'Excluded', 'priority': 1,
                     'owner': None, 'archived': excluded_state},
                ]), [])

    def test_input_is_not_mutated(self):
        for sequence_type in (list, tuple):
            with self.subTest(sequence_type=sequence_type.__name__):
                items = sequence_type([
                    {'id': 'active', 'label': ' Active ', 'priority': 1,
                     'owner': None, 'archived': False, 'extra': ['keep']},
                    {'id': 'archived', 'label': ' Archived ', 'priority': 2,
                     'owner': '', 'archived': True},
                ])
                before = copy.deepcopy(items)
                active = active_rows(items)
                archived = archived_rows(items)
                self.assertEqual(items, before)
                active[0]['label'] = 'Changed active output'
                archived[0]['label'] = 'Changed archived output'
                self.assertEqual(items, before)

    def test_existing_views_keep_counts_previews_and_heading(self):
        items = [
            {'id': 'a', 'label': ' A ', 'priority': 1, 'owner': None,
             'archived': False},
            {'id': 'b', 'label': 'B', 'priority': 3, 'owner': '',
             'archived': False},
            {'id': 'c', 'label': 'C', 'priority': 2, 'owner': 'C',
             'archived': False},
            {'id': 'd', 'label': ' D ', 'priority': 2, 'owner': None,
             'archived': True},
            {'id': 'e', 'label': 'E', 'priority': 4, 'owner': '',
             'archived': True},
            {'id': 'f', 'label': 'F', 'priority': 1, 'owner': 'F',
             'archived': True},
        ]
        self.assertEqual(queue_view(items), {
            'heading': 'Team queue',
            'count': 3,
            'preview': [
                {'id': 'b', 'label': 'B', 'priority': 3, 'owner': ''},
                {'id': 'c', 'label': 'C', 'priority': 2, 'owner': 'C'},
            ],
        })
        self.assertEqual(archive_view(items), {
            'count': 3,
            'preview': [
                {'id': 'e', 'label': 'E', 'priority': 4, 'owner': ''},
                {'id': 'd', 'label': 'D', 'priority': 2,
                 'owner': 'Former member'},
            ],
        })


if __name__ == '__main__':
    unittest.main()
