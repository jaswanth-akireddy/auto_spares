# Photo studio

How the supplier's product photos were turned into clean, logo-free store photos
(December 2026, with the supplier's permission to remove their branding).

## Result

- 218 supplier products, 597 source photos, 551 cleaned photos (2048 px JPEG).
- Photos that could not be made clean (logo walls, hand-held shots, broken cut-outs,
  duplicates) were dropped. Every product kept at least one photo.

## Kinds of job (`plan/jobs_sorted.json`)

| kind | what happens | code |
| --- | --- | --- |
| C | Logo prints and placards are removed with LaMa inpainting, the product is cut out (IS-Net matte) and placed on a soft studio backdrop with a contact shadow; small cut-outs are upscaled with Real-ESRGAN | `pipeline.cutout`, `compose.place` |
| R | Real photo kept whole; logo placards, plates, watermarks and stickers inside the listed `boxes` are inpainted, then gently levelled and sharpened | `batch.keep_photo` |
| K | A crop (`roi`) of a supplier banner, cleaned like R. Banner car shots marked `post: whiteout` were then put on pure white (`bgclean.whiteout`) | `batch.keep_photo`, `bgclean.py` |
| T | Technical drawing padded to a white square | `batch.tech` |

Per-job options: `roi`, `boxes`, `excl`, `wmpoly`, `placard` (`True` = loose plate
detection, `'none'` = off), `bd` (force backdrop mode), `marks: false` (keep printed
brand logos of genuine branded goods intact), `solid: true` (no hole removal, for
chrome and glossy parts).

## Models (not in the repo)

- `big-lama.pt` (TorchScript LaMa, github.com/Sanster/models)
- `isnet-general-use.onnx` (rembg release)
- `realesr-general-x4v3.pth` (Real-ESRGAN)

Set `RL_MODELS` to their folder. `RL_LAMA` (inpaint size, 896 used), `RL_THREADS`,
`RL_OUT` and `RL_SRC` set the rest.

## Running

```
python3 batch.py plan/jobs_sorted.json     # skips photos that already exist in RL_OUT
python3 plan/build_manifest.py             # writes plan/manifest.json for the upload page
python3 qa.py 0001 0002 ...                # contact sheet at /tmp/qa.jpg
```

## Upload

`upload-page/index.html` is the private Claude page that replaced the store photos through
the owner's Shopify connection: for each product it stages the new photos, attaches them
(keeping variant photos linked), then deletes the old supplier photos. It is safe to run
again: products that already carry their `redline-` photos are skipped. The photos travel
as six uncompressed zip packs stored as page assets; `manifest.json` gives each photo's byte
range inside its pack.
