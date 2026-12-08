# Esperer catalogue import

Supplier: Esperer Techno Commercial LLP, Kochi, Kerala (GST 32AAIFE4808L1ZE), from their IndiaMART catalogue.

## What is in the store

- 193 products, live on the Online Store, all tagged `supplier:esperer`.
- They come from 224 IndiaMART listings. Where the supplier lists the same part in several colours or finishes, it became one product with a colour/finish option (44 listings went into 18 such products).
- Prices are the IndiaMART prices, which exclude GST.
- Inventory is not tracked (dropship), so products never show as sold out.
- Photos are the supplier's own, at 500 x 500. Many carry the supplier's watermark.

## Finding the supplier listing for an order

Every variant has a SKU of the form `ESP-<IndiaMART product id>`. The SKU shows on the order. Look it up in `esperer-products.csv` to get the supplier URL, the supplier's own title and the unit they price by.

A few variants have a suffix on the SKU:

| Suffix | Meaning |
| --- | --- |
| `-BLK`, `-WHT`, `-RED` | Colour option on a single listing |
| `-GB`, `-CF`, `-BC` | Gloss black, carbon, body-coloured |
| `-L`, `-R`, `-PAIR` | Swift Type 3 headlights by side |

`ESP-RLINE-BADGE-BLK` and `ESP-RLINE-BADGE-RED` came from listings without an IndiaMART id.

## How it is organised

- **Part type** is the product type: Body kits, Bumpers and diffusers, Side skirts, Spoilers, Grilles, Bonnets, Eyelids, Badges and logos, Exterior trim, Headlights, Tail lights, Fog lamps and LED, Gear knobs, Steering, Paddle shifters, Interior, Exhaust, Air filters, Brakes and Suspension. Each type has its own smart collection.
- **Group collections** cover several types at once: Exterior (`exterior-parts`), Lighting (`lighting`), Interior upgrades (`interior-upgrades`) and Performance (`performance`).
- **Car brand** is a `make-*` tag, and each brand has a smart collection: Volkswagen, Skoda, Maruti Suzuki, Honda, Hyundai, Toyota, BMW, Mercedes-Benz, Audi, Mahindra, Land Rover and Universal fit.
- **Part brand** is the vendor: Brembo, BMC, Bilstein, Triple S, Lumax and Brake Kraft. Unbranded parts, including Esperer's own label, are sold as Red Line.
- **Main menu** (`red-line-main-menu`) has these headings: Shop by car, Exterior, Lighting, Interior, Performance, Fit check and Contact.

## Naming

- Tuner and trim names carry "-Style" (GTI-Style, AMG-Style, vRS-Style, Mugen-Style, R-Line-Style and so on), because the parts are aftermarket replicas.
- Supplier spelling has been cleaned up.
- Every product says what it fits. Safety-critical parts (airbag covers, steering wheels, brakes, suspension) tell the buyer to use a qualified fitter.

## Not imported

| Listing | Reason |
| --- | --- |
| 4 Akrapovic-branded exhaust tips | Replicas of a trademarked brand |
| BMC Honda CB350 filter, Eibach springs, Dr Nano coilovers | No price on IndiaMART |
| Swift GT Type 3 bumper kit | IndiaMART page no longer loads |
| Swift GT Type 3 side skirts | Listing had no link or photo |
| 2 duplicate listings | Merged: Jetta GLI grille, red-strip DSG knob |

About 55 more listings exist on IndiaMART but could not be reached. Its category pages show only the first 20 items.

## To check with the supplier

- Brembo P85121 is listed twice: at ₹14,800 (Polo/Vento/Ameo 1.2) and at ₹6,013 (Prime, Rapid/Fabia/Polo/Vento).
- VW Jetta LED headlights (₹35,000): does the price cover one side or the pair?
- Bilstein B6 for Polo (₹80,000): sold as a set. Confirm it is all four dampers.
- Rear quarter-glass covers, mirror covers and eyelids are priced per piece on IndiaMART. Confirm whether a piece is one side or both.

## Files

- `esperer-products.csv`: every listing with its SKU, supplier URL, price, unit, type, car makes, Shopify product id and status.
- `scripts/`: the parsing, classification and batching scripts used for the import.
