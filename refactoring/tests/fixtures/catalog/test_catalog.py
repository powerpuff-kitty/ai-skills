"""Legacy checks supplied with the synthetic project."""

import unittest

from catalog import available_products, featured_products


class CatalogTests(unittest.TestCase):
    def setUp(self):
        self.products = [
            {"id": "a", "enabled": True, "regions": ["eu"], "rank": 2,
             "featured": True},
            {"id": "b", "enabled": True, "regions": ["eu"], "rank": 1,
             "featured": False},
            {"id": "c", "enabled": False, "regions": ["eu"], "rank": 0,
             "featured": True},
        ]

    def test_available_values(self):
        self.assertEqual(
            [row["id"] for row in list(available_products(self.products, "eu"))],
            ["b", "a"],
        )

    def test_featured_values(self):
        self.assertEqual(
            [row["id"] for row in list(featured_products(self.products, "eu"))],
            ["a"],
        )


if __name__ == "__main__":
    unittest.main()
