# Shopify store data backup

Snapshot of redlineautomotives.myshopify.com, exported through the Shopify Admin API on 10 December 2026.

| File | What it holds |
|---|---|
| `shop.json` | Store name, contact details, currency and address |
| `products.json` | All 218 products and 274 variants: IDs, handles, titles, descriptions, types, vendors, tags, options, SKUs and prices |
| `products.csv` | The same products in Shopify's product-import CSV layout, so they can be re-imported from the admin (Products > Import) |
| `collections.json` | All 40 collections; the two hand-picked ones (fresh-off-the-bench, frontpage) list their products, the rest fill themselves from product tags and types |
| `menus.json` | The 6 navigation menus |
| `pages.json` | Online store pages |
| `_raw/` | Compact page-by-page export and `build.py`, which regenerates `products.json` and `products.csv` (`python3 _raw/build.py`) |

Product photos are in `../product-photos/`: the original supplier photos are in `with-logo/` and the cleaned studio photos are in `no-logo/`. The CSV leaves the image columns empty, so attach images from that folder after an import.

Not included:

- Orders, customers and payment data. These hold customers' personal details, so they are not kept in a code repository.
- The theme's code. Download it from the admin (Online Store > Themes > ... > Download theme file); Shopify emails a zip of the whole theme.
- Inventory levels, which change daily.
