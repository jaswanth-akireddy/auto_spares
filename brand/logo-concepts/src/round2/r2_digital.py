"""Round 2 · D · Digital Dash: lettering built like an 80s digital dashboard display, under a sweeping
bar-graph tach that lights up to the red line."""
import math
from geo import *

SUB = "SairaX-600.ttf"
SKEW = 9.0


def seg_poly(p, q, t, g):
    """Display segment from p to q (skeleton), thickness t, gap g at each end, pointed (hexagonal) ends."""
    (x0, y0), (x1, y1) = p, q
    L = math.hypot(x1 - x0, y1 - y0)
    ux, uy = (x1 - x0) / L, (y1 - y0) / L
    nx, ny = -uy, ux
    a = (x0 + ux * g, y0 + uy * g)
    b = (x1 - ux * g, y1 - uy * g)
    h = t / 2
    return Polygon([a,
                    (a[0] + ux * h + nx * h, a[1] + uy * h + ny * h),
                    (b[0] - ux * h + nx * h, b[1] - uy * h + ny * h),
                    b,
                    (b[0] - ux * h - nx * h, b[1] - uy * h - ny * h),
                    (a[0] + ux * h - nx * h, a[1] + uy * h - ny * h)])


def diag_poly(p, q, t, g):
    """Diagonal segment: a parallelogram with ends cut horizontal, so it nests between bars."""
    (x0, y0), (x1, y1) = p, q
    L = math.hypot(x1 - x0, y1 - y0)
    ux, uy = (x1 - x0) / L, (y1 - y0) / L
    a = (x0 + ux * g * 1.6, y0 + uy * g * 1.6)
    b = (x1 - ux * g * 1.6, y1 - uy * g * 1.6)
    hw = t / 2 / max(0.2, abs(uy))      # horizontal half-width that keeps the stroke weight ~t
    hw = t * 0.62
    return Polygon([(a[0] - hw, a[1]), (a[0] + hw, a[1]), (b[0] + hw, b[1]), (b[0] - hw, b[1])])


def cell(W=68.0, H=100.0, t=12.0, g=2.0):
    """Skeleton points and segment builders for one character cell (y down, top at -H, baseline 0)."""
    Lx, Rx, Cx = t / 2, W - t / 2, W / 2
    T, B, M = -H + t / 2, -t / 2, -H / 2
    S = {}
    S["a"] = seg_poly((Lx, T), (Rx, T), t, g)
    S["a1"] = seg_poly((Lx, T), (Cx, T), t, g)
    S["a2"] = seg_poly((Cx, T), (Rx, T), t, g)
    S["b"] = seg_poly((Rx, T), (Rx, M), t, g)
    S["c"] = seg_poly((Rx, M), (Rx, B), t, g)
    S["d"] = seg_poly((Lx, B), (Rx, B), t, g)
    S["d1"] = seg_poly((Lx, B), (Cx, B), t, g)
    S["d2"] = seg_poly((Cx, B), (Rx, B), t, g)
    S["e"] = seg_poly((Lx, M), (Lx, B), t, g)
    S["f"] = seg_poly((Lx, T), (Lx, M), t, g)
    S["g"] = seg_poly((Lx, M), (Rx, M), t, g)
    S["g1"] = seg_poly((Lx, M), (Cx, M), t, g)
    S["g2"] = seg_poly((Cx, M), (Rx, M), t, g)
    S["i"] = seg_poly((Cx, T), (Cx, M), t, g)
    S["l"] = seg_poly((Cx, M), (Cx, B), t, g)
    # diagonals between the inner edges of the frame
    ix0, ix1 = Lx + t * 0.5, Rx - t * 0.5
    iy0, iy1, my = T + t * 0.5, B - t * 0.5, M
    S["h"] = diag_poly((ix0, iy0), (Cx, my - t * 0.5), t, g)
    S["j"] = diag_poly((ix1, iy0), (Cx, my - t * 0.5), t, g)
    S["k"] = diag_poly((Cx, my + t * 0.5), (ix0, iy1), t, g)
    S["m"] = diag_poly((Cx, my + t * 0.5), (ix1, iy1), t, g)
    # sharp-D chevron sides
    S["s1"] = seg_poly((Cx + t * 0.35, T), (Rx, M - t * 0.2), t, g)
    S["s2"] = seg_poly((Rx, M + t * 0.2), (Cx + t * 0.35, B), t, g)
    S["a1"] = seg_poly((Lx, T), (Cx + t * 0.35, T), t, g)
    S["d1"] = seg_poly((Lx, B), (Cx + t * 0.35, B), t, g)
    return S


GLYPHS = {
    "R": ["a", "b", "f", "e", "g", "m"],
    "E": ["a", "d", "e", "f", "g"],
    "D": ["a1", "d1", "e", "f", "s1", "s2"],
    "L": ["d", "e", "f"],
    "I": ["a", "d", "i", "l"],
    "N": ["b", "c", "e", "f", "h", "m"],
}


def seg_word(txt, W=62.0, H=100.0, t=13.0, g=2.2, track=14.0, skew=SKEW, ghost=False, x=0.0):
    S = cell(W, H, t, g)
    on, off = [], []
    k = math.tan(math.radians(skew))
    for ch in txt:
        if ch == " ":
            x += W * 0.55
            continue
        segs = GLYPHS[ch]
        for name in ("a", "b", "c", "d", "e", "f", "g1", "g2", "h", "j", "k", "m", "i", "l", "a1", "d1", "s1", "s2", "g"):
            if name not in segs and name in ("a1", "d1", "s1", "s2", "g"):
                continue   # extra shapes only when used
            if name in ("g1", "g2") and "g" in segs:
                continue
            if ch == "D" and name in ("a", "d", "b", "c"):
                if name not in segs:
                    continue
            geom = affinity.translate(S[name], x, 0)
            geom = affinity.affine_transform(geom, [1, -k, 0, 1, 0, 0])
            (on if name in segs else off).append(geom)
        x += W + track
    return unary_union(on), unary_union(off), x - track


def sweep(width, x0=0.0, base=-160.0, n=24, h0=10.0, h1=64.0, bar_w=0.56, red_from=0.78, skew=SKEW, rise=46.0):
    """Bar-graph tach: bars along a rising curve, longer as revs climb; the last ones red."""
    k = math.tan(math.radians(skew))
    pitch = width / n
    ink, red = [], []
    for i in range(n):
        u = i / (n - 1)
        hh = h0 + (h1 - h0) * u ** 1.3
        yb = base - rise * (u ** 2)             # band bottom curves upward as it goes right
        x = x0 + i * pitch
        w = pitch * bar_w
        poly = Polygon([(x, yb), (x + w, yb), (x + w, yb - hh), (x, yb - hh)])
        poly = affinity.affine_transform(poly, [1, -k, 0, 1, 0, 0])
        (red if u >= red_from else ink).append(poly)
    return unary_union(ink), unary_union(red)


def lockup(ghost=True, sub=True, bars=True):
    on, off, wx = seg_word("REDLINE")
    L = Logo()
    if ghost:
        L.add("soft", off)
    L.add("ink", on)
    x0, y0, x1, y1 = on.bounds
    if bars:
        ink, red = sweep(x1 - x0 + 4, x0 + 9, base=-120, n=24, h0=9, h1=44, rise=30)
        L.add("ink", ink).add("red", red)
    if sub:
        scap = 17.0
        y = 22 + scap
        k = math.tan(math.radians(SKEW))
        tr = fit_tracking(SUB, "AUTOMOTIVES", scap, (x1 - x0) - k * (100 - scap) * 0 - 6)
        st = text(SUB, "AUTOMOTIVES", scap, 0, y, tracking=tr, skew=SKEW)
        st = affinity.translate(st, x0 - st.bounds[0] - k * (y) * 0.0, 0)
        L.add("ink", st)
    return L


def icon():
    """A display 'R' on a dark rounded tile; its leg - the last segment to light - is red."""
    S = cell()
    k = math.tan(math.radians(SKEW))
    on = [S[n] for n in GLYPHS["R"] if n != "m"]
    off = [S[n] for n in ("c", "d", "h", "j", "k", "i", "l")]
    tf = lambda g: affinity.affine_transform(g, [1, -k, 0, 1, 0, 0])
    on = tf(unary_union(on))
    off = tf(unary_union(off))
    leg = tf(S["m"].buffer(2.0, join_style=2))
    x0, y0, x1, y1 = unary_union([on, off, leg]).bounds
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    side = 150
    tile = box(cx - side / 2, cy - side / 2, cx + side / 2, cy + side / 2).buffer(0)
    L = Logo().add("ink", tile).add("paper", on).add("red", leg)
    return L


if __name__ == "__main__":
    pl = {"ink": INK, "red": RED, "paper": BONE, "soft": "#E3DDD1"}
    pd = {"ink": BONE, "red": RED, "paper": INK, "soft": "#2E2E2E"}
    open("/home/claude/logo2/f1.svg", "w").write(svg_doc(lockup(), pl, pad=24, bg=BONE))
    open("/home/claude/logo2/f2.svg", "w").write(svg_doc(lockup(), pd, pad=24, bg="#161616"))
    open("/home/claude/logo2/f3.svg", "w").write(svg_doc(icon(), {"ink": "#161616", "red": RED, "paper": BONE, "soft": "#2A2A2A"}, pad=10, bg=BONE))
