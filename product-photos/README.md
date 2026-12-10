# Product photos

Photos for the 218 products imported from the Esperer catalogue. The supplier agreed to their branding
being removed.

- `with-logo/<product-handle>/` — the supplier's original photos, full size, still carrying their logo.
  Each file is named after the product and the photo's position on the store before the clean-up.
- `no-logo/<product-handle>/` — the cleaned photos (2048 px JPEG, logos, plates and watermarks
  removed), in the order they should appear on the product. These are the files going onto the store.
- `index.csv` — one row per original photo: its product, its old store position, whether it was kept,
  and which cleaned photo(s) came from it. Some supplier banners were cut into more than one photo;
  photos that could not be made clean (logo walls, adverts, duplicates) were dropped.

The tools that made them are in `tools/photo-studio`.
