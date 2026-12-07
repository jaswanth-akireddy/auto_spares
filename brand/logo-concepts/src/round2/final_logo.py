"""Red Line Automotives - final logo (Needle-I).

REDLINE in Archivo Expanded Black Italic; the I is a tach needle swung to the red line, with a run of
dial ticks: three ink before the needle, two red after it. Letters are exported as true curves,
the needle / hub / ticks as exact geometry. The hub's pin is a hole, so the logo sits on any background.
"""
import math
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from geo import *
import r2_needle as A

MAIN, SUB, CAP = A.MAIN, A.SUB, A.CAP
STYLE = "five"


def _curves(fname, txt, cap, x, y, tracking=0.0):
    """True-curve path data for text, same placement as geo.text()."""
    f = font(fname)
    s = cap / f["cap"]
    glyphs, _ = shape_text(fname, txt, tracking)
    pen = SVGPathPen(f["gs"], ntos=lambda v: (f"{v:.1f}".rstrip("0").rstrip(".") or "0"))
    for gname, gx, _ in glyphs:
        f["gs"][gname].draw(TransformPen(pen, (s, 0, 0, -s, x + gx * s, y)))
    return pen.getCommands()


def build(sub=True, style=STYLE, gap=None):
    """Returns dict with ink_d (curves), ink_geom (hub ring + ink ticks), red_geom, geom_all (for bounds)."""
    gap = gap if gap is not None else CAP * 0.075
    left = text(MAIN, "REDL", CAP, 0, 0)
    hub_r = CAP * 0.17
    hy = -hub_r
    hx = left.bounds[2]
    for _ in range(80):
        nd, hub, pin, tk = A.needle_parts(hx, hy, ticks=False)
        d = unary_union([nd, hub]).distance(left)
        if abs(d - gap) < 0.02:
            break
        hx += (gap - d) * 0.9
    nd, hub, pin, tk = A.needle_parts(hx, hy, ticks=True, style=style)
    body = unary_union([nd, hub])
    right0 = text(MAIN, "NE", CAP, 0, 0)
    dx = body.bounds[2]
    for _ in range(120):
        d = affinity.translate(right0, dx, 0).distance(body)
        if abs(d - gap) < 0.02:
            break
        dx += (gap - d) * 0.9
    right = affinity.translate(right0, dx, 0)
    ink_d = _curves(MAIN, "REDL", CAP, 0, 0) + _curves(MAIN, "NE", CAP, dx, 0)
    letters = unary_union([left, right])
    geoms = [letters]
    sub_geom = None
    if sub:
        x0, _, x1, _ = letters.bounds
        scap = CAP * 0.235
        y = CAP * 0.34 + scap
        k = math.tan(math.radians(A.ITALIC))
        target_w = (x1 - x0) - k * (CAP - scap)
        tr = fit_tracking(SUB, "AUTOMOTIVES", scap, target_w)
        st0 = text(SUB, "AUTOMOTIVES", scap, 0, y, tracking=tr)
        ox = (x0 - k * y) - st0.bounds[0]
        ink_d += _curves(SUB, "AUTOMOTIVES", scap, ox, y, tracking=tr)
        sub_geom = affinity.translate(st0, ox, 0)
        geoms.append(sub_geom)
    hub_ring = hub.difference(pin)
    ink_ticks = unary_union([g for r, g in tk if r == "ink"])
    red_geom = unary_union([nd.difference(hub)] + [g for r, g in tk if r == "red"])
    ink_geom = unary_union([hub_ring, ink_ticks])
    geoms += [ink_geom, red_geom]
    return dict(ink_d=ink_d, ink_geom=ink_geom, red_geom=red_geom, all=unary_union(geoms),
                letters=letters, sub=sub_geom, hub=(hx, hy, hub_r))


def icon_parts(style=STYLE, ticks=True):
    nd, hub, pin, tk = A.needle_parts(0, 0, ticks=ticks, style=style)
    ink = unary_union([hub.difference(pin)] + [g for r, g in tk if r == "ink"])
    red = unary_union([nd.difference(hub)] + [g for r, g in tk if r == "red"])
    return ink, red, pin


def svg_wordmark(b, ink="#1F1F1F", red="#C8102E", pad=0.0, bg=None, title="Red Line Automotives",
                 extra_attrs="", width=None, nd=2):
    x0, y0, x1, y1 = b["all"].bounds
    p = pad * (y1 - y0)
    vx, vy, vw, vh = x0 - p, y0 - p, (x1 - x0) + 2 * p, (y1 - y0) + 2 * p
    w = width or vw
    h = w * vh / vw
    bgr = f'<rect x="{vx:.2f}" y="{vy:.2f}" width="{vw:.2f}" height="{vh:.2f}" fill="{bg}"/>' if bg else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vx:.2f} {vy:.2f} {vw:.2f} {vh:.2f}" '
            f'width="{w:.0f}" height="{h:.0f}"{extra_attrs}><title>{title}</title>{bgr}'
            f'<path d="{b["ink_d"]}" fill="{ink}"/>'
            f'<path d="{path_d(b["ink_geom"], nd)}" fill="{ink}" fill-rule="evenodd"/>'
            f'<path d="{path_d(b["red_geom"], nd)}" fill="{red}" fill-rule="evenodd"/></svg>')


def svg_icon(ink="#F2EEE6", red="#C8102E", tile="#1F1F1F", radius=0.22, size=512, pad=0.2, circle_tile=False,
             title="Red Line Automotives", style=STYLE, ticks=True):
    i, r, pin = icon_parts(style, ticks)
    u = unary_union([i, r])
    x0, y0, x1, y1 = u.bounds
    w, h = x1 - x0, y1 - y0
    side = max(w, h) * (1 + 2 * pad)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    vx, vy = cx - side / 2, cy - side / 2
    if tile is None:
        t = ""
    elif circle_tile:
        t = f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{side / 2:.2f}" fill="{tile}"/>'
    else:
        t = f'<rect x="{vx:.2f}" y="{vy:.2f}" width="{side:.2f}" height="{side:.2f}" rx="{side * radius:.2f}" fill="{tile}"/>'
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vx:.2f} {vy:.2f} {side:.2f} {side:.2f}" width="{size}" height="{size}">'
            f'<title>{title}</title>{t}<path d="{path_d(i, 2)}" fill="{ink}" fill-rule="evenodd"/>'
            f'<path d="{path_d(r, 2)}" fill="{red}" fill-rule="evenodd"/></svg>')


def favicon_parts():
    """Bolder needle + hub for 16-48 px use (no ticks)."""
    hub_r = CAP * 0.24
    nd = A.needle_shape(0, 0, CAP * 1.22, hub_r, A.TILT, base_hw=hub_r * 0.78)
    hub = circle(0, 0, hub_r)
    pin = circle(0, 0, hub_r * 0.34)
    return hub.difference(pin), nd.difference(hub)


def svg_favicon(ink="#F2EEE6", red="#C8102E", tile="#1F1F1F", radius=0.22, size=512, pad=0.16):
    i, r = favicon_parts()
    u = unary_union([i, r])
    x0, y0, x1, y1 = u.bounds
    side = max(x1 - x0, y1 - y0) * (1 + 2 * pad)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    vx, vy = cx - side / 2, cy - side / 2
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vx:.2f} {vy:.2f} {side:.2f} {side:.2f}" width="{size}" height="{size}">'
            f'<rect x="{vx:.2f}" y="{vy:.2f}" width="{side:.2f}" height="{side:.2f}" rx="{side * radius:.2f}" fill="{tile}"/>'
            f'<path d="{path_d(i, 2)}" fill="{ink}" fill-rule="evenodd"/><path d="{path_d(r, 2)}" fill="{red}" fill-rule="evenodd"/></svg>')
