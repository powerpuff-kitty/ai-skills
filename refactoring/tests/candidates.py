"""Synthetic accepted and intentionally broken refactoring candidates.

These are evaluator resources, not the raw project supplied to an agent trial.
"""


def _selected(products, region, *, featured_only=False):
    return sorted(
        (product for product in products
         if product["enabled"] and region in product["regions"]
         and (not featured_only or product["featured"])),
        key=lambda product: product["rank"],
    )


class Compatible:
    @staticmethod
    def available_products(products, region):
        return _selected(products, region)

    @staticmethod
    def featured_products(products, region):
        # Preserve feature filtering before ranking, including error ordering.
        return _selected(products, region, featured_only=True)


class LazyResult:
    @staticmethod
    def available_products(products, region):
        return iter(Compatible.available_products(products, region))

    @staticmethod
    def featured_products(products, region):
        return iter(Compatible.featured_products(products, region))


class ReorderedTies:
    @staticmethod
    def available_products(products, region):
        return sorted(Compatible.available_products(products, region),
                      key=lambda product: (product["rank"], product["id"]))

    featured_products = staticmethod(Compatible.featured_products)


class MutatedInput:
    @staticmethod
    def available_products(products, region):
        products.sort(key=lambda product: product["rank"])
        return Compatible.available_products(products, region)

    featured_products = staticmethod(Compatible.featured_products)
