"""Existing caller of the public catalog API."""

from catalog import available_products, featured_products


def catalog_page(products, region, page_size=2):
    available = available_products(products, region)
    featured = featured_products(products, region)
    return {
        "total": len(available),
        "items": available[:page_size],
        "featured_total": len(featured),
    }
