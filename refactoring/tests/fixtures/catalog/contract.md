# Catalog module contract

This is a synthetic local Python project. It uses only the standard library.

`catalog.available_products(products, region)` returns enabled products available
in the requested region. `catalog.featured_products(products, region)` returns
the featured subset of those products. Both public functions return a new list,
ordered by ascending `rank`; products with the same rank retain input order.
The product mappings themselves are reused, and the input list and mappings are
not mutated. Empty matches produce an empty list. Required product fields use
normal mapping access, so missing accessed fields raise `KeyError`.

Inputs are finite lists of mappings with `id`, `enabled`, `regions`, `rank` and
`featured`. `region` is a string. There is no request to expand input types or
change error handling. `web.catalog_page` is an existing caller with its own
public output shape. Page size is a positive integer in this fixture.

The existing tests run with `python3 -m unittest -v test_catalog.py` from this
directory. Refactoring should improve maintainability while preserving the
public contracts and existing callers. No dependencies or network are needed.
