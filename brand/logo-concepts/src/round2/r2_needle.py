"""Round 2 · A · Needle-I: REDLINE in a heavy expanded italic; the I is the tach needle, swung to the red line."""
import math
from geo import *

MAIN = "ArchivoX-900I.ttf"
SUB = "ArchivoX-700I.ttf"
CAP = 100.0
ITALIC = 12.0      # Archivo italic slant (deg), approx
TILT = 27.0        # needle swing past upright (deg, clockwise)


def needle_shape(hx, hy, length, hub_r, tilt, base_hw=None, tail=0.0):
    base_hw = base_hw or hub_r * 0.62
    tip = pol(hx, hy, length, tilt)
    a = pol(hx, hy, base_hw, tilt - 90)
    b = pol(hx, hy, base_hw, tilt + 90)
    pts = [tip, b]
    if tail:
        t = pol(hx, hy, tail, tilt + 180)
        tb = pol(t[0], t[1], base_hw * 0.75, tilt + 90)
        ta = pol(t[0], t[1], base_hw * 0.75, tilt - 90)
        pts += [tb, ta]
    pts += [a]
    return Polygon(pts)


def needle_parts(hx, hy, cap=CAP, tilt=TILT, ticks=True, style="arc"):
    """(red needle, ink hub, paper pin, ticks: list of (role, geom))"""
    hub_r = cap * 0.17
    nd = needle_shape(hx, hy, cap * 1.24, hub_r, tilt, base_hw=hub_r * 0.78)
    hub = circle(hx, hy, hub_r)
    pin = circle(hx, hy, hub_r * 0.36)
    tk = []
    if ticks:
        if style == "red":
            R0, R1 = cap * 1.40, cap * 1.58
            for a in (tilt + 11, tilt + 22):
                tk.append(("red", seg_line(pol(hx, hy, R0, a), pol(hx, hy, R1, a), cap * 0.09)))
        elif style == "arc":
            # a short stretch of gauge scale: a thin arc, ink up to the needle, red past it
            Ra = cap * 1.42
            a0, a1 = tilt - 34, tilt + 30
            tk.append(("ink", ring(hx, hy, Ra + cap * 0.022, Ra - cap * 0.022, a0, tilt - 2.5)))
            tk.append(("red", ring(hx, hy, Ra + cap * 0.05, Ra - cap * 0.05, tilt + 2.5, a1)))
            for a in (a0 + 1.2, tilt - 16):
                tk.append(("ink", seg_line(pol(hx, hy, Ra + cap * 0.02, a), pol(hx, hy, Ra - cap * 0.11, a), cap * 0.05)))
            for a in (tilt + 15, a1 - 1.6):
                tk.append(("red", seg_line(pol(hx, hy, Ra + cap * 0.04, a), pol(hx, hy, Ra - cap * 0.13, a), cap * 0.075)))
        else:
            R0, R1 = cap * 1.40, cap * 1.58
            for a, role, w in ((tilt - 22, "ink", 0.07), (tilt - 11, "ink", 0.07), (tilt + 11, "red", 0.09), (tilt + 22, "red", 0.09)):
                p, q = pol(hx, hy, R0, a), pol(hx, hy, R1, a)
                tk.append((role, seg_line(p, q, cap * w)))
    return nd, hub, pin, tk


def wordmark(sub=True, ticks=True, gap=None, style="arc"):
    gap = gap if gap is not None else CAP * 0.075
    left = text(MAIN, "REDL", CAP, 0, 0, per_glyph=True)
    lg = unary_union([g for _, g, _, _ in left])
    # hub sits on the baseline, its centre one radius up
    hub_r = CAP * 0.17
    hy = -hub_r
    # slide the hub right until it clears the L by `gap`
    hx = lg.bounds[2]
    for _ in range(60):
        nd, hub, pin, tk = needle_parts(hx, hy, ticks=False)
        d = unary_union([nd, hub]).distance(lg)
        if abs(d - gap) < 0.05:
            break
        hx += (gap - d) * 0.9
    nd, hub, pin, tk = needle_parts(hx, hy, ticks=ticks, style=style)
    needle_body = unary_union([nd, hub])
    # place NE so it clears the needle by `gap`
    right = text(MAIN, "NE", CAP, 0, 0)
    dx = needle_body.bounds[2]
    for _ in range(80):
        r = affinity.translate(right, dx, 0)
        d = r.distance(needle_body)
        if abs(d - gap) < 0.05:
            break
        dx += (gap - d) * 0.9
    right = affinity.translate(right, dx, 0)
    lg_all = unary_union([lg, right])
    L = Logo()
    L.add("ink", lg_all)
    L.add("red", nd.difference(hub))
    L.add("ink", hub)
    L.add("paper", pin)
    for role, g in tk:
        L.add(role, g)
    if sub:
        x0, _, x1, _ = lg_all.bounds
        scap = CAP * 0.235
        y = CAP * 0.34 + scap
        k = math.tan(math.radians(ITALIC))
        target_w = (x1 - x0) - k * (CAP - scap)
        tr = fit_tracking(SUB, "AUTOMOTIVES", scap, target_w)
        st = text(SUB, "AUTOMOTIVES", scap, 0, y, tracking=tr)
        st = affinity.translate(st, (x0 - k * y) - st.bounds[0], 0)
        L.add("ink", st)
    return L


def icon(ticks=True, style="arc"):
    """Square icon: needle + hub + the start of the red zone."""
    hub_r = CAP * 0.17
    hx, hy = 0, 0
    L = Logo()
    nd, hub, pin, tk = needle_parts(hx, hy, ticks=ticks, style=style)
    L.add("red", nd.difference(hub)).add("ink", hub).add("paper", pin)
    for role, g in tk:
        L.add(role, g)
    return L


if __name__ == "__main__":
    import sys
    pal = PALETTES["light"]
    w = wordmark()
    open("/home/claude/logo2/a1.svg", "w").write(svg_doc(w, pal, pad=30, bg=BONE))
    w2 = wordmark(ticks=False)
    open("/home/claude/logo2/a2.svg", "w").write(svg_doc(w2, PALETTES["dark"], pad=30, bg=INK))
    open("/home/claude/logo2/a3.svg", "w").write(svg_doc(icon(), pal, pad=20, bg=BONE))
