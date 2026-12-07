# Logo in the theme

- `snippets/rl-logo.liquid`: the compact Needle-I wordmark as inline SVG. Charcoal parts use `currentColor`, so the logo follows the header's text colour; the needle and the red ticks stay `#C8102E`.
- `blocks/_header-logo.liquid`: both `{% render 'image' ... %}` calls are wrapped in
  `{%- if settings.logo == blank and settings.logo_inverse == blank -%}{%- render 'rl-logo' -%}{%- else -%} ... {%- endif -%}`.
  Picking a logo image in Theme settings > Logo still takes over.
- `assets/rl-favicon.svg` + `layout/theme.liquid`: when no favicon is set in theme settings, the browser tab uses the SVG needle icon.
  A PNG favicon (`brand/logo/png/redline-favicon-512.png`) can be set in Theme settings > Logo and favicon for older browsers and phone home screens.
- `blocks/logo.liquid` (used on the password page): when no logo image is set, it now renders `{% render 'rl-logo', full: true %}` (the full logo, 340 px wide on desktop, 260 px on mobile) instead of the shop name as text.
