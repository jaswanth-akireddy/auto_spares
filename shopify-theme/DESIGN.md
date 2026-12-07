# Red Line Automotives — design contract

## Brand overview
Online store for car parts and upgrades in India: NGK spark plugs, downpipes, coilovers, BMC air filters, service kits (standard and performance), body kits, Volkswagen and other OEM parts, and projector lights and accessories. Bikes are out of scope for now. Buyers are car enthusiasts aged roughly 18–35 who modify their vehicles and find products through Instagram Reels and YouTube. They should feel they have walked into a builder's garage run by people who love machines: passionate, hands-on, honest about fit.

## Design thesis
A builder's workshop on paper: off-white workbench, charcoal steel, one red signal colour, and huge condensed type that shouts like a garage sign.

## Colors
| Name | Value | Token | Role |
| --- | --- | --- | --- |
| Workbench | #F2EEE6 | color_palette.background | Page surface |
| Charcoal | #1F1F1F | color_palette.foreground | Text, dark bands, rules |
| Grease | #4A4A4A | color_palette.color1 | Secondary text (7.9:1 on Workbench) |
| Dust | #CFC8BA | color_palette.color2 | Borders, inputs, muted text on Charcoal |
| Redline | #C8102E | section `accent` settings, primary button | Calls to action, hover, the hero bar |
| Redline dark | #A50D26 | rl-base.css | Hover on red buttons |
Red is punctuation only: buttons, hover states, one stripe per hero. Never body text on Workbench.

## Typography
- Display: Anton (anton_n4), fallback Impact / Arial Narrow condensed sans. Headings sentence case, line-height 0.92–1, letter-spacing -0.01em. Hero clamp(56px, 9vw, 152px); section heads clamp(44px, 6vw, 88px).
- Body: Work Sans 400/600 (work_sans_n4, work_sans_n6), fallback system sans. 16px base, 1.55–1.6 line height, 40–55ch measure.
- No italics, no ALL CAPS headings.

## Spacing and composition
- Container: max 1440px, inline padding clamp(20px, 4vw, 56px) (`.rl-wrap`).
- Section rhythm: 72–128px vertical on desktop, 48–64px on mobile.
- Radius 0 everywhere (buttons, cards, inputs). No shadows; heavy 2px charcoal rules instead.
- Bands alternate Workbench and Charcoal to pace the page.

## Components
- Primary button: Redline fill, white text, 52px min height, 0 radius; hover Redline dark and lifts 2px.
- Ghost button: 2px currentColor border on dark photos; hover fills Workbench.
- Dark button: Charcoal fill, Workbench text; hover Redline.
- Ride tile (Shop by your ride): outlined tile on Charcoal, Anton label, hover fills Redline.
- Category row: full-width rule-separated row, Anton title, note right, arrow; hover turns Redline.
- Product card: theme product card, 0 radius, price in body font.
- Header: theme header on Workbench; announcement bar carries the WhatsApp fit-check line.
- Footer: theme footer on Workbench.

## Dos and don'ts
- Do show real vehicles and real hands fitting parts; every product photo on a vehicle.
- Do keep fit information (make, model, years) visible near every price.
- Don't use stock studio white-background shots as hero images.
- Don't add badges, eyebrows, gradients beyond the hero's photo darkening, or decorative shapes.
- Don't use red for long text or more than one red element per screen area.

## Motion philosophy
Mechanical and quick: 0.2s ease on colour, small 2–6px translations on hover (arrows slide, buttons lift), all transforms gated behind prefers-reduced-motion: no-preference. No scroll-jacking or parallax.
