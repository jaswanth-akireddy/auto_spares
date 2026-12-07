"""Red Line Automotives logo marks. Every mark is about the rev limiter: the point on the tach where the red zone starts."""
import math
from textpath import text_path, text_on_arc, cap_height, shape

RED = "#C8102E"
INK = "#1F1F1F"
BONE = "#F2EEE6"
WHITE = "#FFFFFF"


def pol(cx, cy, r, deg):
    """deg clockwise from 12 o'clock."""
    a = math.radians(deg)
    return cx + r * math.sin(a), cy - r * math.cos(a)


def arc_d(cx, cy, r, a0, a1):
    x0, y0 = pol(cx, cy, r, a0)
    x1, y1 = pol(cx, cy, r, a1)
    large = 1 if (a1 - a0) % 360 > 180 else 0
    return f"M{x0:.2f} {y0:.2f} A{r} {r} 0 {large} 1 {x1:.2f} {y1:.2f}"


def ring_seg(cx, cy, r_out, r_in, a0, a1):
    """Filled annular segment, square ends."""
    o0 = pol(cx, cy, r_out, a0); o1 = pol(cx, cy, r_out, a1)
    i1 = pol(cx, cy, r_in, a1); i0 = pol(cx, cy, r_in, a0)
    large = 1 if (a1 - a0) % 360 > 180 else 0
    return (f"M{o0[0]:.2f} {o0[1]:.2f} A{r_out} {r_out} 0 {large} 1 {o1[0]:.2f} {o1[1]:.2f} "
            f"L{i1[0]:.2f} {i1[1]:.2f} A{r_in} {r_in} 0 {large} 0 {i0[0]:.2f} {i0[1]:.2f} Z")


# ---------------------------------------------------------------- 1. NEEDLE
# 0 rpm at -120 deg, 8000 rpm at +120 deg. The red line (limiter) sits at 6500 rpm.
SWEEP0, SWEEP1 = -125, 125
def rpm_deg(rpm):
    return SWEEP0 + (SWEEP1 - SWEEP0) * rpm / 8000.0
REDLINE_DEG = rpm_deg(6500)


def needle_mark(ink=INK, red=RED, detail=True, bg=None, paper=None):
    """Gauge mark in a 200x200 box. The needle sits exactly where black turns red."""
    cx, cy = 100, 104
    R_OUT, R_IN = (92, 74) if detail else (94, 70)
    parts = []
    if bg:
        parts.append(f'<rect width="200" height="200" fill="{bg}"/>')
    # ink arc up to the red line, red arc beyond it
    parts.append(f'<path d="{ring_seg(cx, cy, R_OUT, R_IN, SWEEP0, REDLINE_DEG)}" fill="{ink}"/>')
    parts.append(f'<path d="{ring_seg(cx, cy, R_OUT, R_IN, REDLINE_DEG, SWEEP1)}" fill="{red}"/>')
    if detail:
        # tick marks: cut into the ink ring as gaps (drawn in bg colour later) -> instead draw inner ticks
        for k in range(0, 9):
            if k * 1000 >= 6500:
                continue
            a = rpm_deg(k * 1000)
            p0 = pol(cx, cy, R_IN - 8, a); p1 = pol(cx, cy, R_IN - 20, a)
            parts.append(f'<line x1="{p0[0]:.2f}" y1="{p0[1]:.2f}" x2="{p1[0]:.2f}" y2="{p1[1]:.2f}" stroke="{ink}" stroke-width="5"/>')
        for k in range(7, 9):
            a = rpm_deg(k * 1000)
            p0 = pol(cx, cy, R_IN - 8, a); p1 = pol(cx, cy, R_IN - 20, a)
            parts.append(f'<line x1="{p0[0]:.2f}" y1="{p0[1]:.2f}" x2="{p1[0]:.2f}" y2="{p1[1]:.2f}" stroke="{red}" stroke-width="5"/>')
    # needle: long taper from a counterweight through the hub to the red line
    a = REDLINE_DEG
    tip = pol(cx, cy, R_OUT + 2, a)
    tail = pol(cx, cy, 26, a + 180)
    hw0, hw1 = (9, 6) if detail else (14, 10)
    wl = pol(cx, cy, hw0, a - 90); wr = pol(cx, cy, hw0, a + 90)
    tl = pol(tail[0], tail[1], hw1, a - 90); tr = pol(tail[0], tail[1], hw1, a + 90)
    parts.append(f'<path d="M{tip[0]:.2f} {tip[1]:.2f} L{wr[0]:.2f} {wr[1]:.2f} L{tr[0]:.2f} {tr[1]:.2f} '
                 f'L{tl[0]:.2f} {tl[1]:.2f} L{wl[0]:.2f} {wl[1]:.2f} Z" fill="{red}"/>')
    parts.append(f'<circle cx="{cx}" cy="{cy}" r="{15 if detail else 21}" fill="{ink}"/>')
    parts.append(f'<circle cx="{cx}" cy="{cy}" r="5" fill="{paper or bg or BONE}"/>')
    return "\n".join(parts)


# ---------------------------------------------------------------- 2. SHIFT (datalog)
def _poly_d(geom):
    """shapely (Multi)Polygon -> SVG path data (evenodd-safe)."""
    from shapely.geometry import Polygon, MultiPolygon
    polys = [geom] if isinstance(geom, Polygon) else list(getattr(geom, "geoms", []))
    out = []
    for p in polys:
        if p.is_empty or not isinstance(p, Polygon):
            continue
        for ring in [p.exterior, *p.interiors]:
            cs = list(ring.coords)[:-1]
            out.append("M" + " L".join(f"{x:.2f} {y:.2f}" for x, y in cs) + " Z")
    return " ".join(out)


def shift_trace(ink, lim, x0=14, y0=190, stroke=19, uid="s", gears=((60, 128), (116, 104), (176, None)),
                xend=None, xmax=10000, ymax=10000):
    """The RPM trace as a filled outline (no clip paths): a mitred stroke cut flat at `lim`, the limiter."""
    from shapely.geometry import LineString, box
    pts = [(x0, y0)]
    for gx, drop in gears:
        pts.append((gx, lim - 40))
        if drop is not None:
            pts.append((gx, drop))
    if xend:
        pts.append((xend, lim - 40))
    band = LineString(pts).buffer(stroke / 2, cap_style=2, join_style=2, mitre_limit=20)
    cut = band.intersection(box(-1000, lim, xmax, ymax))
    return f'<path d="{_poly_d(cut)}" fill="{ink}"/>'


def shift_mark(ink=INK, red=RED, bg=None, uid="s", w=200, h=200, stroke=17):
    """RPM-over-time trace: every gear climbs to the red line, the limiter cuts it flat, the upshift drops it."""
    parts = []
    if bg:
        parts.append(f'<rect width="{w}" height="{h}" fill="{bg}"/>')
    pad = 8
    bar_top, bar_h = h * 0.17, h * 0.10
    lim = bar_top + bar_h
    base = h - pad - stroke * 0.3
    span = base - lim
    x0 = pad + stroke * 0.3
    xs = [x0 + (w - pad - x0) * f for f in (0.30, 0.64, 1.0)]
    drops = [lim + span * 0.52, lim + span * 0.36, None]
    parts.append(shift_trace(ink, lim, x0=x0, y0=base, stroke=stroke, uid=uid, gears=list(zip(xs, drops)), xmax=w - pad, ymax=h))
    parts.append(f'<rect x="{pad}" y="{bar_top:.1f}" width="{w - 2 * pad}" height="{bar_h:.1f}" fill="{red}"/>')
    return "\n".join(parts)


# ---------------------------------------------------------------- 3. SHIFT LIGHT / bar tach
def bars_mark(ink=INK, red=RED, bg=None, n=6, nred=2):
    """Digital bar tach: bars climb to the limiter, last ones red. 200x200 box."""
    parts = []
    if bg:
        parts.append(f'<rect width="200" height="200" fill="{bg}"/>')
    base = 176
    gap = 8
    w = (180 - gap * (n - 1)) / n
    skew = 0.22
    for i in range(n):
        h = 40 + (146 - 40) * (i / (n - 1)) ** 1.15
        x = 10 + i * (w + gap)
        col = red if i >= n - nred else ink
        top = base - h
        # parallelogram slanted forward
        dx = skew * h
        parts.append(f'<path d="M{x:.2f} {base} L{x + w:.2f} {base} L{x + w + dx:.2f} {top:.2f} L{x + dx:.2f} {top:.2f} Z" fill="{col}"/>')
    return "\n".join(parts)


# ---------------------------------------------------------------- 4. R-NEEDLE monogram
def r_mark(ink=INK, red=RED, bg=None, hub=None):
    """Letter R: the bowl is a tach arc that runs into the red; the leg is the needle."""
    parts = []
    if bg:
        parts.append(f'<rect width="200" height="200" fill="{bg}"/>')
    sw = 36
    x0, top, bot = 28, 14, 186
    mid = 116
    by = (top + mid) / 2
    ro = (mid - top) / 2
    ri = ro - sw
    bx = 108
    parts.append(f'<rect x="{x0}" y="{top}" width="{sw}" height="{bot - top}" fill="{ink}"/>')
    parts.append(f'<rect x="{x0 + sw - 1}" y="{top}" width="{bx - x0 - sw + 1.5}" height="{sw}" fill="{ink}"/>')
    parts.append(f'<rect x="{x0 + sw - 1}" y="{mid - sw}" width="{bx - x0 - sw + 1.5}" height="{sw}" fill="{ink}"/>')
    red_at = 98
    parts.append(f'<path d="{ring_seg(bx, by, ro, ri, 0, red_at)}" fill="{ink}"/>')
    parts.append(f'<path d="{ring_seg(bx, by, ro, ri, red_at, 180.4)}" fill="{red}"/>')
    # needle leg: pivot hub on the bowl's lower arm, tapering to a point at bottom right
    pv = (x0 + sw + 30, mid - sw / 2)
    tip = (180, bot)
    ang = math.atan2(tip[1] - pv[1], tip[0] - pv[0])
    nx, ny = -math.sin(ang), math.cos(ang)
    hw = sw / 2
    a = (pv[0] + nx * hw, pv[1] + ny * hw)
    b = (pv[0] - nx * hw, pv[1] - ny * hw)
    parts.append(f'<path d="M{a[0]:.2f} {a[1]:.2f} L{b[0]:.2f} {b[1]:.2f} L{tip[0]:.2f} {tip[1]:.2f} Z" fill="{ink}"/>')
    parts.append(f'<circle cx="{pv[0]:.2f}" cy="{pv[1]:.2f}" r="6.5" fill="{hub or BONE}"/>')
    return "\n".join(parts)


def svg(inner, w=200, h=200, vb=None):
    vb = vb or f"0 0 {w} {h}"
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}" width="{w}" height="{h}">{inner}</svg>'
