# Logo concepts

Every concept is built on the name: the red line is the rev limiter, the point on the tach where the dial turns red.

1. **Needle** (recommended): a gauge with the needle parked exactly where black turns red.
2. **Upshift**: a datalog rev trace; every gear climbs into the red limiter bar and is cut flat.
3. **R-Needle**: an R whose bowl is the dial sweeping into the red and whose leg is the needle.
4. **Gauge badge**: round dial-face badge for stickers and merch, pairs with 1.

- `svg/`: logos with all type outlined (no fonts needed).
- `src/`: Python that draws them (fontTools + HarfBuzz for outlined type, shapely for the trace).
- `*.dc.html`, `canvas.json`: the design canvas boards.

Fonts used: Anton, Barlow Condensed (SIL Open Font License).
