# Logo concepts

Every concept is built on the name: the red line is the rev limiter, the point on the tach where the dial turns red.

1. **Needle** (recommended): a gauge with the needle parked exactly where black turns red.
2. **Upshift**: a datalog rev trace; every gear climbs into the red limiter bar and is cut flat.
3. **R-Needle**: an R whose bowl is the dial sweeping into the red and whose leg is the needle.
4. **Gauge badge**: round dial-face badge for stickers and merch, pairs with 1.

## Round 2

5. **Needle-I**: REDLINE in a heavy wide italic; the I is the tach needle, parked where the scale turns red.
6. **In the Red**: every letter is a rev bar with its top in the red; the tips line up into the red line.
7. **Tach Type**: the name is the dial; R-E-D-L-I-N-E replace the numbers 0 to 6 on a rev counter.
8. **Digital Dash**: 80s digital-dashboard lettering under a bar-graph tach.
9. **Shift Light**: the LED strip from a race steering wheel above a wide wordmark.

Round 2 SVGs are in `svg/round2/`, the code in `src/round2/`.

- `svg/`: logos with all type outlined (no fonts needed).
- `src/`: Python that draws them (fontTools + HarfBuzz for outlined type, shapely for the trace).
- `*.dc.html`, `canvas.json`: the design canvas boards.

Fonts used: Anton, Barlow Condensed, Archivo, Saira (all SIL Open Font License).
