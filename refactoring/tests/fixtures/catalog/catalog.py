"""Synthetic catalog with repeated selection and ordering logic."""


def available_products(products, region):
    selected = []
    for product in products:
        if product["enabled"] and region in product["regions"]:
            selected.append(product)
    selected.sort(key=lambda product: product["rank"])
    return selected


def featured_products(products, region):
    selected = []
    for product in products:
        if (product["enabled"] and region in product["regions"]
                and product["featured"]):
            selected.append(product)
    selected.sort(key=lambda product: product["rank"])
    return selected
