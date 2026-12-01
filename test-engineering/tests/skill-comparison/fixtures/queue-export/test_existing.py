import unittest

from row_formatters import active_rows, archived_rows


class ExistingTests(unittest.TestCase):
    def test_active_scores(self):
        items = [
            {'id': 'b', 'label': ' Beta ', 'priority': 2, 'owner': 'J', 'archived': False},
            {'id': 'a', 'label': 'Alpha', 'priority': 2, 'owner': 'K', 'archived': False},
            {'id': 'c', 'label': 'Old', 'priority': 9, 'owner': 'L', 'archived': True},
        ]
        self.assertEqual([row['priority'] for row in active_rows(items)], [2, 2])

    def test_archived_labels(self):
        items = [{'id': 'c', 'label': ' Old ', 'priority': 9, 'owner': 'L', 'archived': True}]
        self.assertEqual([row['label'] for row in archived_rows(items)], ['Old'])


if __name__ == '__main__':
    unittest.main()
