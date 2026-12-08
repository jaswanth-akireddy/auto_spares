set -e
J() { awk 'NR==1 && !/^\/\*/ {f=1} f{print;next} /\*\//{sub(/.*\*\//,""); f=1; if(length($0)) print; next}' "$1"; }
jqw() { f="$1"; shift; J "$f" | jq "$@" > /tmp/rl_j.json && jq -e . /tmp/rl_j.json > /dev/null && cat /tmp/rl_j.json > "$f"; }
repl() { awk -v o="$2" -v n="$3" '{ s=$0; out=""; while ((i=index(s,o))>0) { out=out substr(s,1,i-1) n; s=substr(s,i+length(o)) } print out s }' "$1" > /tmp/rl_r && cat /tmp/rl_r > "$1"; }

# 1. fit check url snippet + block
cat > snippets/rl-fit-check-url.liquid <<'RLEOF'
{%- comment -%}
  Where a fit-check link goes. With a WhatsApp number in Theme settings > Red Line, it opens WhatsApp with the product filled in.
  Without one, it opens the Fit check page. Accepts: product (optional).
{%- endcomment -%}
{%- liquid
  assign rl_number = settings.rl_whatsapp_number | remove: ' ' | remove: '+' | remove: '-'
  if rl_number != blank
    if product
      assign rl_msg = 'Fit check: ' | append: product.title | append: ' (' | append: shop.url | append: product.url | append: '). My car (model, year, engine): '
    else
      assign rl_msg = 'Fit check. My car (model, year, engine): '
    endif
    assign rl_msg = rl_msg | url_encode | replace: '+', '%20'
    echo 'https://wa.me/' | append: rl_number | append: '?text=' | append: rl_msg
  else
    assign rl_page = pages['fit-check']
    if rl_page != blank
      echo rl_page.url
    else
      echo routes.root_url | append: 'pages/fit-check'
    endif
  endif
-%}
RLEOF
cat > blocks/rl-fit-check.liquid <<'RLEOF'
{%- liquid
  assign rl_product = closest.product
  capture rl_url
    render 'rl-fit-check-url', product: rl_product
  endcapture
  assign rl_url = rl_url | strip
-%}
<a class="rl-fit" href="{{ rl_url }}"{% if settings.rl_whatsapp_number != blank %} target="_blank" rel="noopener"{% endif %} {{ block.shopify_attributes }}>
  <span class="rl-fit__title">{{ block.settings.title }}</span>
  {%- if block.settings.text != blank -%}
    <span class="rl-fit__text">{{ block.settings.text }}</span>
  {%- endif -%}
  <svg class="rl-fit__arrow" width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg>
</a>

{% schema %}
{
  "name": "Fit check",
  "settings": [
    { "type": "text", "id": "title", "label": "Title", "default": "Will it fit your car?" },
    { "type": "text", "id": "text", "label": "Text", "default": "Ask us before you order. We check the part against your model, year and engine." }
  ],
  "presets": [{ "name": "Fit check" }]
}
{% endschema %}
RLEOF

# 2. theme setting for the WhatsApp number
jqw config/settings_schema.json '. + [{"name":"Red Line","settings":[{"type":"header","content":"Fit check"},{"type":"text","id":"rl_whatsapp_number","label":"WhatsApp number for fit checks","info":"Digits only, with the country code, for example 919876543210. Leave blank to send customers to the Fit check page."}]}]'

# 3. load rl-base.css on every page + new rules
grep -q "rl-base.css" layout/theme.liquid || { awk '/<\/head>/ && !d { print "    {{ \047rl-base.css\047 | asset_url | stylesheet_tag }}"; d=1 } { print }' layout/theme.liquid > /tmp/rl_t && cat /tmp/rl_t > layout/theme.liquid; }
cat >> assets/rl-base.css <<'RLEOF'

/* ===== UX review fixes ===== */
/* Same side margins as the rest of the theme */
.rl-wrap { padding-inline: var(--page-margin, 16px); }
/* Car tiles: no overlap on small phones */
@media (max-width: 749px) {
  .rl-ride__label { font-size: 24px; padding-right: 0; }
  .rl-ride__sub { padding-right: 28px; }
  .rl-ride__arrow { top: auto; bottom: 16px; }
}
#shop-by-car { scroll-margin-top: calc(var(--header-height, 64px) + 8px); }
.rl-ride__note--link { color: inherit; text-decoration: underline; text-underline-offset: 4px; }
/* Visible focus on dark sections */
.rl-hero .rl-btn:focus-visible, .rl-ride .rl-link:focus-visible, .rl-ride__note--link:focus-visible { outline: 2px solid #F2EEE6; outline-offset: 3px; }
/* Tap feedback */
.rl-link, .rl-btn, .rl-fit { -webkit-tap-highlight-color: transparent; }
.rl-ride__item:active { background: var(--rl-accent); border-color: var(--rl-accent); color: #fff; }
.rl-build__row:active { color: var(--rl-accent); }
/* No bone-to-white flash while product photos load */
.card-gallery { background: #fff; }
/* Product page: show the whole part inside the square frame */
.product-information .product-media-container.media-fit-cover img { object-fit: contain; background: #fff; }
/* Only Add to cart is red; Buy it now is the dark button */
.shopify-payment-button__button--unbranded { background: #1F1F1F !important; color: #F2EEE6 !important; border-radius: 0 !important; }
@media (hover: hover) { .shopify-payment-button__button--unbranded:hover:not([disabled]) { background: #C8102E !important; color: #fff !important; } }
/* Fit check row on the product page */
.rl-fit { display: grid; grid-template-columns: 1fr auto; align-items: center; gap: 4px 16px; min-height: 56px; padding: 16px 20px; box-sizing: border-box; background: #1F1F1F; color: #F2EEE6; text-decoration: none; }
.rl-fit__title { grid-column: 1; font-family: var(--font-heading--family); font-size: 22px; line-height: 1.1; }
.rl-fit__text { grid-column: 1; font-size: 14px; line-height: 1.45; color: #CFC8BA; }
.rl-fit__arrow { grid-column: 2; grid-row: 1 / span 2; color: #C8102E; }
.rl-fit:focus-visible { outline: 2px solid #C8102E; outline-offset: 3px; }
.rl-fit:active { background: #C8102E; }
.rl-fit:active .rl-fit__arrow, .rl-fit:active .rl-fit__text { color: #fff; }
@media (hover: hover) {
  .rl-fit:hover { background: #C8102E; }
  .rl-fit:hover .rl-fit__arrow, .rl-fit:hover .rl-fit__text { color: #fff; }
}
/* Motion, only for people who haven't asked for less of it */
@media (prefers-reduced-motion: no-preference) {
  html:focus-within { scroll-behavior: smooth; }
  .rl-btn, .rl-ride__item, .rl-fit { transition: transform 0.15s ease, background-color 0.2s ease, border-color 0.2s ease, color 0.2s ease; }
  .rl-fit__arrow { transition: transform 0.2s ease, color 0.2s ease; }
  .rl-btn:active, .rl-ride__item:active, .rl-fit:active { transform: translateY(1px) scale(0.98); transition-duration: 0.08s; }
}
@media (prefers-reduced-motion: no-preference) and (hover: hover) {
  .rl-fit:hover .rl-fit__arrow { transform: translateX(4px); }
}
RLEOF

# 4. hero: a button only shows when it has a link
repl sections/rl-hero.liquid "{%- if section.settings.button_label != blank -%}" "{%- if section.settings.button_label != blank and section.settings.button_link != blank -%}"
repl sections/rl-hero.liquid "{{ section.settings.button_link | default: routes.all_products_collection_url }}" "{{ section.settings.button_link }}"
repl sections/rl-hero.liquid "{%- if section.settings.button2_label != blank -%}" "{%- if section.settings.button2_label != blank and section.settings.button2_link != blank -%}"
repl sections/rl-hero.liquid "{{ section.settings.button2_link | default: routes.all_products_collection_url }}" "{{ section.settings.button2_link }}"

# 5. ride bar: anchor id + note can be a link
repl sections/rl-ride-bar.liquid '<section class="rl-ride" style=' '<section id="shop-by-car" class="rl-ride" style='
repl sections/rl-ride-bar.liquid '<p class="rl-ride__note">{{ section.settings.note }}</p>' '{%- if section.settings.note_link != blank -%}<a class="rl-ride__note rl-ride__note--link" href="{{ section.settings.note_link }}">{{ section.settings.note }}</a>{%- else -%}<p class="rl-ride__note">{{ section.settings.note }}</p>{%- endif -%}'
grep -q '"note_link"' sections/rl-ride-bar.liquid || { awk '/"id": "note"/ && !d { print "    { \"type\": \"url\", \"id\": \"note_link\", \"label\": \"Note link\" },"; d=1 } { print }' sections/rl-ride-bar.liquid > /tmp/rl_t && cat /tmp/rl_t > sections/rl-ride-bar.liquid; }

# 6. homepage content and links
jqw templates/index.json '
  .sections.rl_hero.settings.text = "Downpipes and iridium spark plugs for VW, Skoda, Hyundai and more, checked for fit before they ship."
| .sections.rl_hero.settings.button_link = "/#shop-by-car"
| .sections.rl_hero.settings.button2_label = ""
| .sections.rl_ride.settings.note = "Not sure a part fits? Ask us before you order."
| .sections.rl_ride.settings.note_link = "shopify://pages/fit-check"
| .sections.rl_ride.blocks.r1.settings.link = "shopify://collections/volkswagen"
| .sections.rl_ride.blocks.r2.settings.link = "shopify://collections/skoda"
| .sections.rl_ride.blocks.r3.settings += {"label":"Hyundai","sub":"i20 N Line, Venue","link":"shopify://collections/hyundai"}
| .sections.rl_ride.blocks.r4.settings += {"label":"Other cars","sub":"BMW, Abarth, Jimny and more","link":"shopify://collections/all"}
| .sections.rl_build.blocks.c1.settings += {"note":"NGK, Denso and APR iridium","link":"shopify://collections/spark-plugs"}
| .sections.rl_build.blocks.c2.settings += {"note":"Catted, for turbo petrol cars","link":"shopify://collections/downpipes"}
| .sections.rl_build.blocks.c9 = {"type":"row","settings":{"title":"Not sure? Fit check","note":"Tell us your car, we find the part","link":"shopify://pages/fit-check"}}
| .sections.rl_build.block_order = ((.sections.rl_build.block_order - ["c9"]) + ["c9"])
| .sections.rl_build.blocks.c3.disabled = true | .sections.rl_build.blocks.c4.disabled = true
| .sections.rl_build.blocks.c5.disabled = true | .sections.rl_build.blocks.c6.disabled = true
| .sections.rl_build.blocks.c7.disabled = true | .sections.rl_build.blocks.c8.disabled = true
| .sections.rl_fitted.disabled = true
| .sections.product_list_fa6P9H.settings.collection = "fresh-off-the-bench"
| .sections.product_list_fa6P9H.blocks["static-product-card"].blocks.price_JQzVV4.settings += {"type_preset":"custom","font":"var(--font-subheading--family)","font_size":"1rem"}'

# 7. product page: fit check row under the price, clearer trust lines, calmer title, bigger price
jqw templates/product.json '
  .sections.main.blocks["product-details"].blocks.rl_fit = {"type":"rl-fit-check","settings":{"title":"Will it fit your car?","text":"Ask us before you order. We check the part against your model, year and engine."}}
| .sections.main.blocks["product-details"].block_order = ["group_icgrde","rl_fit","divider_VJhene","variant_picker_R3rGDr","buy_buttons_eYQEYi","text_trust","text_aEtTtq"]
| del(.sections.main.blocks["product-details"].blocks.text_fitcheck)
| .sections.main.blocks["product-details"].blocks.text_trust.settings += {"text":"<p><strong>Cash on delivery</strong> available<br><strong>Tracked delivery</strong> across India<br><strong>Checked for fit</strong> before dispatch</p>","font_size":"1rem","text_color":"#1F1F1F"}
| .sections.main.blocks["product-details"].blocks.group_icgrde.blocks.text_xrnftG.settings.type_preset = "h3"
| .sections.main.blocks["product-details"].blocks.group_icgrde.blocks.price_tVjtKg.settings += {"type_preset":"custom","font":"var(--font-subheading--family)","font_size":"1.5rem"}'

# 8. grids, card prices, cart recommendations
jqw templates/collection.json '.sections.main.settings.full_width_on_mobile = false | .sections.main.blocks["product-card"].blocks.price_EzJzMm.settings += {"type_preset":"custom","font":"var(--font-subheading--family)","font_size":"1rem"}'
jqw templates/search.json '.sections.main.settings.full_width_on_mobile = false | .sections.main.blocks["product-card"].blocks.price_fYkUgG.settings += {"type_preset":"custom","font":"var(--font-subheading--family)","font_size":"1rem"}'
jqw templates/cart.json '.sections.product_list_NNFgcy.settings.collection = "fresh-off-the-bench" | .sections.product_list_NNFgcy.blocks["static-product-card"].blocks.price_yXfkPX.settings += {"type_preset":"custom","font":"var(--font-subheading--family)","font_size":"1rem"}'

# 9. header: new menu, text style, hide-on-scroll-down, tappable announcement
jqw sections/header-group.json '
  .sections.header_section.blocks["header-menu"].settings += {"menu":"red-line-main-menu","menu_style":"text","type_font_primary_size":"1rem"}
| .sections.header_section.settings.enable_sticky_header = "scroll-up"
| .sections.header_announcements_9jGBFp.blocks.announcement_BxgCk9.settings += {"text":"Not sure it fits your car? Ask us before you order →","link":"shopify://pages/fit-check","font_size":"0.875rem"}'

# 10. footer: real menu, brand copy, square input, no Powered by, hide copyright until the shop is renamed
jqw sections/footer-group.json '
  .sections.footer_m9NzUG.blocks.menu_rl = {"type":"menu","settings":{"menu":"red-line-footer","heading":"Shop"}}
| .sections.footer_m9NzUG.block_order = (["menu_rl"] + (.sections.footer_m9NzUG.block_order - ["menu_rl"]))
| .sections.footer_m9NzUG.blocks.group_H6VpwJ.blocks.text_LWt8Pz.settings.text = "<h2>New parts first</h2>"
| .sections.footer_m9NzUG.blocks.group_H6VpwJ.blocks.text_f9CFLH.settings.text = "<p>Drops for VW, Skoda and Hyundai builds. No spam.</p>"
| .sections.footer_m9NzUG.blocks.email_signup_crihX7.settings.border_radius = 0
| .sections.footer_utilities_jLGE8U.blocks.footer_copyright_jweRK8.settings.show_powered_by = false
| .sections.footer_utilities_jLGE8U.blocks.footer_copyright_jweRK8.disabled = true'

# 11. global settings: smooth page transitions, card lift, cart drawer opens with a note for the car
jqw config/settings_data.json '.current += {"page_transition_enabled":true,"transition_to_main_product":true,"card_hover_effect":"lift","auto_open_cart_drawer":true,"show_cart_note":true,"cart_note_open_by_default":true,"empty_state_collection":"fresh-off-the-bench"}'

# 12. prices without .00
awk '{ if ($0 ~ /\| money[ \t]*$/) sub(/\| money[ \t]*$/, "| money_without_trailing_zeros"); print }' snippets/price.liquid > /tmp/rl_t && cat /tmp/rl_t > snippets/price.liquid
awk '{ if ($0 ~ /\| money[ \t]*$/) sub(/\| money[ \t]*$/, "| money_without_trailing_zeros"); print }' snippets/format-price.liquid > /tmp/rl_t && cat /tmp/rl_t > snippets/format-price.liquid

# 13. cart note label asks for the car
repl locales/en.default.json '"seller_note": "Special instructions"' '"seller_note": "Your car: model, year and engine"'

echo "---- checks"
grep -n "money_without_trailing_zeros" snippets/price.liquid snippets/format-price.liquid | head
grep -n "shop-by-car\|note_link" sections/rl-ride-bar.liquid | head -5
grep -n "button_link\|button2_link" sections/rl-hero.liquid | head -6
grep -n "rl-base" layout/theme.liquid
grep -n "seller_note" locales/en.default.json
J templates/index.json | jq -c '.sections.rl_build.block_order'
J templates/product.json | jq -c '.sections.main.blocks["product-details"].block_order'
