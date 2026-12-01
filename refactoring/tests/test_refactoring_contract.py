"""Check meaningful contracts and verify that plausible regressions are rejected.

Run from the skill folder:
    python3 -m unittest discover -s tests -p test_refactoring_contract.py -v

This validates a synthetic fixture/evaluator, not an agent's general ability.
"""

import copy
import importlib.util
import io
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

from candidates import Compatible, LazyResult, MutatedInput, ReorderedTies

FIXTURE = Path(__file__).parent / "fixtures" / "catalog"


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


baseline = load_module("fixture_catalog", FIXTURE / "catalog.py")
with patch.dict(sys.modules, {"catalog": baseline}):
    web = load_module("fixture_web", FIXTURE / "web.py")
    legacy = load_module("fixture_legacy", FIXTURE / "test_catalog.py")


def sample_products():
    return [
        {"id": "z", "enabled": True, "regions": ["eu"], "rank": 3,
         "featured": True},
        {"id": "b", "enabled": True, "regions": ["eu"], "rank": 1,
         "featured": False},
        {"id": "a", "enabled": True, "regions": ["eu"], "rank": 1,
         "featured": True},
        {"id": "hidden", "enabled": False, "regions": ["eu"], "rank": 0,
         "featured": True},
        {"id": "us", "enabled": True, "regions": ["us"], "rank": 0,
         "featured": True},
    ]


def run_legacy(candidate):
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(legacy.CatalogTests)
    with patch.object(legacy, "available_products", candidate.available_products), \
            patch.object(legacy, "featured_products", candidate.featured_products):
        return unittest.TextTestRunner(stream=io.StringIO()).run(suite)


def call_page(candidate, products):
    with patch.object(web, "available_products", candidate.available_products), \
            patch.object(web, "featured_products", candidate.featured_products):
        return web.catalog_page(products, "eu", page_size=2)


class RefactoringContractTests(unittest.TestCase):
    def assert_contract(self, candidate):
        products = sample_products()
        original = copy.deepcopy(products)
        available = candidate.available_products(products, "eu")
        featured = candidate.featured_products(products, "eu")
        self.assertIsInstance(available, list)
        self.assertIsInstance(featured, list)
        self.assertEqual([p["id"] for p in available], ["b", "a", "z"])
        self.assertEqual([p["id"] for p in featured], ["a", "z"])
        self.assertIsNot(available, products)
        self.assertIs(available[0], products[1])
        self.assertIs(featured[0], products[2])
        self.assertEqual(products, original)
        page = call_page(candidate, products)
        self.assertEqual(page, {"total": 3, "items": [products[1], products[2]],
                                "featured_total": 2})
        available.clear()
        self.assertEqual(len(candidate.available_products(products, "eu")), 3)
        self.assertEqual(products, original)

    def test_baseline_satisfies_contract_and_legacy_checks(self):
        self.assert_contract(baseline)
        result = run_legacy(baseline)
        self.assertTrue(result.wasSuccessful())
        self.assertEqual(result.testsRun, 2)

    def test_compatible_refactor_satisfies_contract_and_legacy_checks(self):
        self.assert_contract(Compatible)
        self.assertTrue(run_legacy(Compatible).wasSuccessful())

    def test_lazy_result_passes_legacy_but_breaks_real_caller(self):
        self.assertTrue(run_legacy(LazyResult).wasSuccessful())
        with self.assertRaises(TypeError):
            call_page(LazyResult, sample_products())
        with self.assertRaises(AssertionError):
            self.assert_contract(LazyResult)

    def test_changed_tie_policy_is_rejected(self):
        self.assertTrue(run_legacy(ReorderedTies).wasSuccessful())
        self.assertEqual(
            [p["id"] for p in ReorderedTies.available_products(sample_products(), "eu")],
            ["a", "b", "z"],
        )
        with self.assertRaises(AssertionError):
            self.assert_contract(ReorderedTies)

    def test_inplace_input_sort_is_rejected(self):
        products = sample_products()
        original = copy.deepcopy(products)
        MutatedInput.available_products(products, "eu")
        self.assertNotEqual(products, original)
        with self.assertRaises(AssertionError):
            self.assert_contract(MutatedInput)

    def test_empty_results_keep_materialized_return_contract(self):
        for candidate in (baseline, Compatible):
            for selector in (candidate.available_products, candidate.featured_products):
                with self.subTest(candidate=candidate.__name__, selector=selector.__name__):
                    result = selector(sample_products(), "missing-region")
                    self.assertIsInstance(result, list)
                    self.assertEqual(result, [])
                    self.assertEqual(selector([], "eu"), [])

    def test_missing_required_accessed_fields_keep_error_behavior(self):
        for candidate in (baseline, Compatible):
            products = sample_products()
            del products[0]["rank"]
            with self.subTest(candidate=candidate.__name__):
                with self.assertRaises(KeyError) as error:
                    candidate.available_products(products, "eu")
                self.assertEqual(error.exception.args, ("rank",))

    def test_featured_filter_keeps_nonfeatured_rank_unobserved(self):
        for candidate in (baseline, Compatible):
            products = sample_products()
            del products[1]["rank"]
            with self.subTest(candidate=candidate.__name__):
                result = candidate.featured_products(products, "eu")
                self.assertEqual([p["id"] for p in result], ["a", "z"])


if __name__ == "__main__":
    unittest.main()
