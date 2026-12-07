"""Round 2 · B · The Cut: heavy squared letters sliced near the top by one red line, the limiter.
The top of every letter is cut off and lifted, like a stencil plate."""
from geo import *

MAIN = "SairaX-900.ttf"
SUB = "SairaX-600.ttf"
CAP = 100.0


def cut_word(txt, cap=CAP, cut_at=0.70, gap=0.20, line=0.11, lift=0.0, shear=0.0, tracking=0.02, extend=(0.0, 0.0)):
    """Letters with a horizontal gap at cut_at*cap; a red line of thickness `line` (fraction of cap) fills the gap's middle.
    lift: extra upward shift of the tops; shear: rightward shift of the tops (fraction of cap)."""
    g = text(MAIN, txt, cap, 0, 0, tracking=tracking)
    yc = -cap * cut_at
    gh = cap * gap
    x0, y0, x1, y1 = g.bounds
    bottom = g.intersection(box(x0 - 50, yc + gh / 2, x1 + 50, y1 + 50))
    top = g.intersection(box(x0 - 50, y0 - 50, x1 + 50, yc - gh / 2))
    top = affinity.translate(top, cap * shear, -cap * lift)
    lh = cap * line
    ex0, ex1 = extend
    red = box(x0 - cap * ex0, yc - lh / 2 - cap * lift / 2, x1 + cap * ex1 + cap * shear, yc + lh / 2 - cap * lift / 2)
    return bottom, top, red


def lockup(cut_at=0.70, gap=0.22, line=0.12, extend=(0.0, 0.0), sub=True, txt="RED LINE"):
    bottom, top, red = cut_word(txt, cut_at=cut_at, gap=gap, line=line, extend=extend)
    L = Logo().add("ink", unary_union([bottom, top])).add("red", red)
    if sub:
        word = unary_union([bottom, top])
        x0, _, x1, _ = word.bounds
        scap = CAP * 0.2
        y = CAP * 0.36 + scap
        tr = fit_tracking(SUB, "AUTOMOTIVES", scap, x1 - x0)
        st = text(SUB, "AUTOMOTIVES", scap, 0, y, tracking=tr)
        st = affinity.translate(st, x0 - st.bounds[0], 0)
        L.add("ink", st)
    return L


def icon():
    """R, cut, on a square tile; the red line runs edge to edge."""
    cap = 100
    bottom, top, red = cut_word("R", cap=cap, cut_at=0.70, gap=0.22, line=0.12, tracking=0)
    r = unary_union([bottom, top])
    x0, y0, x1, y1 = r.bounds
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    side = cap * 1.62
    tile = box(cx - side / 2, cy - side / 2, cx + side / 2, cy + side / 2)
    ry0, ry1 = red.bounds[1], red.bounds[3]
    L = Logo().add("ink", tile)
    L.add("paper", r)
    L.add("red", box(cx - side / 2, ry0, cx + side / 2, ry1))
    return L


if __name__ == "__main__":
    pal = PALETTES["light"]
    a = lockup()
    b = lockup(cut_at=0.66, extend=(0.35, 0.35))
    c = lockup(cut_at=0.30)
    for n, l in (("b1", a), ("b2", b), ("b3", c)):
        open(f"/home/claude/logo2/{n}.svg", "w").write(svg_doc(l, pal, pad=30, bg=BONE))
    open("/home/claude/logo2/b4.svg", "w").write(svg_doc(icon(), pal, pad=20, bg=BONE))


def ceiling_word(txt, cap=CAP, cut_at=0.84, gap=0.035, extend=(0.0, 0.0), tracking=0.02, main=None):
    """Letters cut flat just under cap height; the red line sits on them as the ceiling."""
    g = text(main or MAIN, txt, cap, 0, 0, tracking=tracking)
    x0, y0, x1, y1 = g.bounds
    yc = -cap * cut_at
    body = g.intersection(box(x0 - 50, yc, x1 + 50, y1 + 50))
    red = box(x0 - cap * extend[0], -cap - cap * 0.0, x1 + cap * extend[1], yc - cap * gap)
    return body, red


def ceiling_lockup(cut_at=0.84, gap=0.035, extend=(0.0, 0.0), sub=True, txt="RED LINE", main=None, tracking=0.02):
    body, red = ceiling_word(txt, cut_at=cut_at, gap=gap, extend=extend, main=main, tracking=tracking)
    L = Logo().add("ink", body).add("red", red)
    if sub:
        x0, _, x1, _ = unary_union([body, red]).bounds
        scap = CAP * 0.2
        y = CAP * 0.36 + scap
        tr = fit_tracking(SUB, "AUTOMOTIVES", scap, x1 - x0)
        st = text(SUB, "AUTOMOTIVES", scap, 0, y, tracking=tr)
        st = affinity.translate(st, x0 - st.bounds[0], 0)
        L.add("ink", st)
    return L


def band_lockup(main="Anton-Regular.ttf", txt="RED LINE", cut_at=0.86, band=0.27, gap=0.045, tracking=0.035, sub_font="SairaX-600.ttf", sub_cap=0.12, extend=0.0):
    """The ceiling is a red band carrying AUTOMOTIVES; the letters are cut flat against it."""
    g = text(main, txt, CAP, 0, 0, tracking=tracking)
    x0, y0, x1, y1 = g.bounds
    yc = -CAP * cut_at
    body = g.intersection(box(x0 - 50, yc, x1 + 50, y1 + 50))
    bb = yc - CAP * gap
    bt = bb - CAP * band
    red = box(x0 - CAP * extend, bt, x1 + CAP * extend, bb)
    L = Logo().add("ink", body).add("red", red)
    scap = CAP * sub_cap
    pad = (CAP * band - scap) / 2
    inner_w = (x1 - x0) + 2 * CAP * extend - 2 * pad * 1.6
    tr = fit_tracking(sub_font, "AUTOMOTIVES", scap, inner_w)
    st = text(sub_font, "AUTOMOTIVES", scap, 0, bb - pad, tracking=tr)
    st = affinity.translate(st, (x0 - CAP * extend + pad * 1.6) - st.bounds[0], 0)
    L.add("paper", st)
    return L


def band_icon(main="Anton-Regular.ttf"):
    """R cut flat under a red band, on a charcoal tile."""
    g = text(main, "RL", CAP, 0, 0, tracking=0.03)
    x0, y0, x1, y1 = g.bounds
    yc = -CAP * 0.86
    body = g.intersection(box(x0 - 50, yc, x1 + 50, y1 + 50))
    w = x1 - x0
    side = max(w, CAP) * 1.5
    cx = (x0 + x1) / 2
    top = -CAP - (side - CAP) / 2 + CAP * 0.05
    tile = box(cx - side / 2, top, cx + side / 2, top + side)
    bb = yc - CAP * 0.045
    red = box(cx - side / 2, bb - CAP * 0.2, cx + side / 2, bb)
    return Logo().add("ink", tile).add("paper", body).add("red", red)


def tipped_lockup(main="Anton-Regular.ttf", txt="RED LINE", tip=0.16, gap=0.035, tracking=0.04, sub=True, sub_font="SairaX-600.ttf"):
    """Each letter is a rev bar: its top is in the red. Read across, the red tips make the red line."""
    g = text(main, txt, CAP, 0, 0, tracking=tracking)
    x0, y0, x1, y1 = g.bounds
    ytip = -CAP * (1 - tip)
    red = g.intersection(box(x0 - 50, y0 - 50, x1 + 50, ytip - CAP * gap / 2))
    body = g.intersection(box(x0 - 50, ytip + CAP * gap / 2, x1 + 50, y1 + 50))
    L = Logo().add("ink", body).add("red", red)
    if sub:
        scap = CAP * 0.2
        y = CAP * 0.36 + scap
        tr = fit_tracking(sub_font, "AUTOMOTIVES", scap, x1 - x0)
        st = text(sub_font, "AUTOMOTIVES", scap, 0, y, tracking=tr)
        L.add("ink", affinity.translate(st, x0 - st.bounds[0], 0))
    return L


def tipped_icon(main="Anton-Regular.ttf", tip=0.16, gap=0.035):
    g = text(main, "RL", CAP, 0, 0, tracking=0.05)
    x0, y0, x1, y1 = g.bounds
    ytip = -CAP * (1 - tip)
    red = g.intersection(box(x0 - 50, y0 - 50, x1 + 50, ytip - CAP * gap / 2))
    body = g.intersection(box(x0 - 50, ytip + CAP * gap / 2, x1 + 50, y1 + 50))
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    side = max(x1 - x0, y1 - y0) * 1.55
    tile = box(cx - side / 2, cy - side / 2, cx + side / 2, cy + side / 2)
    return Logo().add("ink", tile).add("paper", body).add("red", red)
