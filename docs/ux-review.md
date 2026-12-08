# UX review and fixes (December 2026)

An independent senior UI/UX review of the live store (Horizon theme), done screen by screen on desktop and mobile. Every fix below was then applied, checked with screenshots at 1440 px and 390 px, and published.

## The verdict, before the fixes

- The look was distinctive and on-brand, but the core promise (the WhatsApp fit check) was plain text in four places, with no link anywhere.
- Finding products was broken: the hero button, all 4 car tiles and all 8 category rows opened the same list of 25 products, and 6 of the 8 categories had no products.
- Product photos were cropped, there were two red buttons, card prices were 12 px, and there were placeholders and dead buttons ("Watch the builds", an empty "fitted on camera" box, "Powered by Shopify", "My Store").

## What changed

### Store setup (Shopify admin data)

| What | Detail |
| --- | --- |
| Category collections | `spark-plugs` (13 products, product type = Spark plugs) and `downpipes` (12, product type = Downpipes). Both are smart, so new products join automatically. |
| Car collections | `volkswagen` (7), `skoda` (6) and `hyundai` (2), each a smart collection on a make tag. |
| Make tags | `make-volkswagen`, `make-skoda` and `make-hyundai`, added to the 13 products that fit those cars. Tag new products the same way and they appear on the right car page. |
| Curated row | `fresh-off-the-bench` (manual, 8 products): VW, Skoda and Hyundai parts first. Used on the homepage, in the cart and as the "no search results" suggestion. |
| Fit check page | `/pages/fit-check`: a contact form asking for make, model, year and engine. |
| Menus | `red-line-main-menu`: Shop by car (Volkswagen, Skoda, Hyundai, All parts), Spark plugs, Downpipes, Fit check, Contact. `red-line-footer`: the same links plus Search. The original Shopify menus are untouched. |

All new collections are published to the Online Store.

### Theme (Horizon, live)

- **Fit check, everywhere and tappable**
  - New theme setting: Theme settings > Red Line > WhatsApp number.
  - New snippet `rl-fit-check-url`: with a number set, fit-check links open WhatsApp with the product name and link filled in. Without one, they open the Fit check page.
  - New block `rl-fit-check`: a dark, full-width row under the price on every product page.
  - The announcement bar and the "Shop by your car" note now link to the fit check too.
- **Homepage**
  - The hero names only parts in stock. "Find parts for my car" jumps to the car tiles. "Watch the builds" is hidden until there is a YouTube link (buttons now only show when they have a link).
  - The car tiles link to their collections. "Hyundai & Kia" is now "Hyundai", and "All cars" is now "Other cars".
  - The category rows show Spark plugs, Downpipes and a new "Not sure? Fit check" row. The six empty categories are hidden, not deleted: switch them back on in the theme editor when products arrive.
  - The empty "Every part, fitted on camera" section is hidden until there's real footage.
- **Product page**
  - The whole part shows inside the square frame: no more cropped downpipe flanges.
  - The order is now title and price, fit check, options, Add to cart (red), Buy it now (dark), then three short trust lines.
  - The title is calmer (h3) and the price is bigger (24 px).
- **Prices** drop the ".00" (Rs. 36,000). Card prices are 16 px semibold instead of 12 px.
- **Header**
  - The new text menu. The header hides while you scroll down and comes back on scroll up, which frees screen space on phones.
  - The announcement is one line on mobile: "Will it fit your car? Ask us first →".
- **Footer**
  - A real menu, brand copy for the email signup and a square input.
  - "Powered by Shopify" is removed. The copyright line is hidden until the shop is renamed from "My Store".
- **Cart**
  - The cart drawer opens when you add to cart.
  - An order note is open by default, labelled "Your car: model, year and engine", which feeds the "checked before dispatch" promise.
- **Smoothness**
  - Page transitions and the product-image transition are on, and product cards lift on hover. All of these are skipped for people who prefer reduced motion.
  - Smooth scrolling, press feedback on buttons and tiles, a white backdrop under loading product photos, and visible focus rings on dark sections.
- **Layout:** car tiles no longer overlap their arrows on small phones, and the side margins match the rest of the theme.
- `rl-base.css` now loads once in `layout/theme.liquid`, so its rules reach every page.

The exact edits are in `shopify-theme/ux-review-edits.sh`. The new files are `shopify-theme/blocks/rl-fit-check.liquid`, `shopify-theme/snippets/rl-fit-check-url.liquid` and `shopify-theme/assets/rl-base.ux-review.css`.

## Still needs the owner

1. **WhatsApp number:** add it in Theme settings > Red Line. Every fit-check link then opens WhatsApp with the product filled in.
2. **Shop name:** Settings > General > Store details > Store name > "Red Line Automotives". Then switch the footer copyright back on in the theme editor (Footer > Copyright).
3. **₹ instead of Rs.:** Settings > General > Store currency > Change formatting: `₹{{amount_no_decimals}}`.
4. **Policies:** returns, shipping (dispatch time, cash-on-delivery fee or limit), terms and a grievance contact. Also confirm cash on delivery is switched on as a payment method.
5. **Real media:** a hero photo, a Reel or video cover and photos of parts on cars. Then switch the "fitted on camera" section back on.
6. **Instagram and YouTube links** for the footer and the "Watch the builds" button.
7. **Fitment for each product** (make, model, year, engine), especially for the NGK BKR6–9EIX, Denso and APR plugs, which name no car.
8. **Product descriptions** still end with "send your car's model... on WhatsApp". Once the WhatsApp number is in, that line can stay. If there's no number, it can be removed from all 25 in one bulk edit (not done here: it rewrites every product description).
9. **Search filters:** in the Search & Discovery app, use Product type, Vendor (labelled "Brand") and Price, and remove Availability (stock isn't tracked).

Remove the storefront password only after items 1 to 4 are done.
