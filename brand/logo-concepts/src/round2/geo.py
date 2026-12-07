"""Geometry toolkit for round-2 logos: type as real polygons (shapely), so marks can be cut,
spaced by true distance, measured exactly and turned into die-cut stickers."""
import math
import uharfbuzz as hb
from fontTools.ttLib import TTFont
from fontTools.pens.basePen import BasePen
from shapely.geometry import Polygon, MultiPolygon, LineString, Point, box, GeometryCollection
from shapely.ops import unary_union
from shapely import affinity

FONT_DIR = "/home/claude/logo2/fonts/"
RED, INK, BONE, WHITE = "#C8102E", "#1F1F1F", "#F2EEE6", "#FFFFFF"
PALETTES = {
    "light": {"ink": INK, "red": RED, "paper": BONE, "soft": "#CFC8BA"},
    "dark": {"ink": BONE, "red": RED, "paper": INK, "soft": "#4A4A4A"},
    "red": {"ink": BONE, "red": INK, "paper": RED, "soft": "#E0606F"},
    "white": {"ink": INK, "red": RED, "paper": WHITE, "soft": "#D9D4CB"},
}

_fonts = {}


def font(name):
    if name not in _fonts:
        path = FONT_DIR + name
        face = hb.Face(hb.Blob.from_file_path(path))
        tt = TTFont(path)
        _fonts[name] = dict(hb=hb.Font(face), tt=tt, gs=tt.getGlyphSet(), upem=tt["head"].unitsPerEm,
                            cap=(getattr(tt["OS/2"], "sCapHeight", 0) or int(0.7 * tt["head"].unitsPerEm)))
    return _fonts[name]


class FlatPen(BasePen):
    def __init__(self, gs, steps=14):
        super().__init__(gs)
        self.contours, self.cur, self.steps = [], [], steps

    def _moveTo(self, p):
        self.cur = [p]

    def _lineTo(self, p):
        self.cur.append(p)

    def _curveToOne(self, p1, p2, p3):
        p0 = self._getCurrentPoint()
        for i in range(1, self.steps + 1):
            t = i / self.steps; m = 1 - t
            self.cur.append((m**3 * p0[0] + 3 * m * m * t * p1[0] + 3 * m * t * t * p2[0] + t**3 * p3[0],
                             m**3 * p0[1] + 3 * m * m * t * p1[1] + 3 * m * t * t * p2[1] + t**3 * p3[1]))

    def _qCurveToOne(self, p1, p2):
        p0 = self._getCurrentPoint()
        for i in range(1, self.steps + 1):
            t = i / self.steps; m = 1 - t
            self.cur.append((m * m * p0[0] + 2 * m * t * p1[0] + t * t * p2[0],
                             m * m * p0[1] + 2 * m * t * p1[1] + t * t * p2[1]))

    def _closePath(self):
        if len(self.cur) > 2:
            self.contours.append(self.cur)
        self.cur = []

    _endPath = _closePath


def _signed_area(pts):
    return 0.5 * sum(pts[i][0] * pts[i - 1][1] - pts[i - 1][0] * pts[i][1] for i in range(len(pts)))


def glyph_geom(fname, gname):
    """Glyph outline (font units, y up) as a shapely geometry with nonzero fill."""
    f = font(fname)
    pen = FlatPen(f["gs"])
    f["gs"][gname].draw(pen)
    cs = [c for c in pen.contours if len(c) >= 3]
    if not cs:
        return GeometryCollection()
    areas = [_signed_area(c) for c in cs]
    main = max(range(len(cs)), key=lambda i: abs(areas[i]))
    sgn = 1 if areas[main] > 0 else -1
    fills = [Polygon(c).buffer(0) for c, a in zip(cs, areas) if a * sgn > 0]
    holes = [Polygon(c).buffer(0) for c, a in zip(cs, areas) if a * sgn < 0]
    g = unary_union(fills)
    if holes:
        g = g.difference(unary_union(holes))
    return g


def shape_text(fname, text, tracking=0.0, features=None):
    f = font(fname)
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    hb.shape(f["hb"], buf, features or {"kern": True, "liga": False})
    order = f["tt"].getGlyphOrder()
    out, x = [], 0
    for i, (info, pos) in enumerate(zip(buf.glyph_infos, buf.glyph_positions)):
        out.append((order[info.codepoint], x + pos.x_offset, pos.x_advance))
        x += pos.x_advance + (tracking * f["upem"] if i < len(buf.glyph_infos) - 1 else 0)
    return out, x


def place(g, s, x, y, skew=0.0):
    """font units (y up) -> svg (y down), scale s, origin at (x, baseline y), optional slant in degrees."""
    k = math.tan(math.radians(skew))
    return affinity.affine_transform(g, [s, k * -s * -1, 0, -s, x, y]) if skew else affinity.affine_transform(g, [s, 0, 0, -s, x, y])


def text(fname, txt, cap, x=0.0, y=0.0, tracking=0.0, skew=0.0, per_glyph=False, features=None):
    """Text whose capital height is `cap` px with baseline at y. Returns geometry (or list of (char, geom, x0, adv))."""
    f = font(fname)
    s = cap / f["cap"]
    glyphs, adv = shape_text(fname, txt, tracking, features)
    parts = []
    for (gname, gx, ga), ch in zip(glyphs, txt):
        gg = glyph_geom(fname, gname)
        if gg.is_empty:
            parts.append((ch, gg, x + gx * s, ga * s))
            continue
        g = affinity.affine_transform(gg, [s, s * math.tan(math.radians(skew)), 0, -s, x + gx * s, y])
        parts.append((ch, g, x + gx * s, ga * s))
    if per_glyph:
        return parts
    return unary_union([p[1] for p in parts if not p[1].is_empty])


def fit_tracking(fname, txt, cap, width, skew=0.0):
    """Tracking (em) so the inked width of txt equals width."""
    g0 = text(fname, txt, cap, skew=skew)
    w0 = g0.bounds[2] - g0.bounds[0]
    f = font(fname)
    s = cap / f["cap"]
    return (width - w0) / (len(txt) - 1) / (s * f["upem"])


def path_d(g, nd=2):
    polys = []
    if isinstance(g, Polygon):
        polys = [g]
    elif hasattr(g, "geoms"):
        for p in g.geoms:
            if isinstance(p, Polygon):
                polys.append(p)
            elif isinstance(p, MultiPolygon):
                polys.extend(p.geoms)
    out = []
    fmt = f"{{:.{nd}f}}"
    for p in polys:
        if p.is_empty:
            continue
        for ring in [p.exterior, *p.interiors]:
            cs = list(ring.coords)[:-1]
            out.append("M" + "L".join(fmt.format(x) + " " + fmt.format(y) for x, y in cs) + "Z")
    return "".join(out)


class Logo:
    """Stack of (role, geometry) layers. Roles: ink, red, paper (knock-outs), soft (ghost)."""

    def __init__(self, layers=None):
        self.layers = list(layers or [])

    def add(self, role, geom):
        if geom is not None and not geom.is_empty:
            self.layers.append((role, geom))
        return self

    def extend(self, other, dx=0, dy=0, sc=1.0):
        for r, g in other.layers:
            gg = affinity.scale(g, sc, sc, origin=(0, 0)) if sc != 1 else g
            self.layers.append((r, affinity.translate(gg, dx, dy)))
        return self

    def solid(self):
        return unary_union([g for r, g in self.layers if r not in ("soft",)])

    def bounds(self, include_soft=True):
        gs = [g for r, g in self.layers if include_soft or r != "soft"]
        u = unary_union(gs)
        return u.bounds

    def moved(self, dx, dy, sc=1.0):
        return Logo().extend(self, dx, dy, sc)

    def svg(self, pal, nd=2):
        out = []
        for r, g in self.layers:
            out.append(f'<path d="{path_d(g, nd)}" fill="{pal[r]}" fill-rule="evenodd"/>')
        return "".join(out)


def normalize(logo, pad=0.0):
    """Translate so bounds start at (pad, pad). Returns (logo, w, h)."""
    x0, y0, x1, y1 = logo.bounds()
    return logo.moved(pad - x0, pad - y0), (x1 - x0) + 2 * pad, (y1 - y0) + 2 * pad


def svg_doc(logo, pal, pad=0.0, bg=None, title="Red Line Automotives", nd=2):
    lg, w, h = normalize(logo, pad)
    b = f'<rect width="{w:.2f}" height="{h:.2f}" fill="{bg}"/>' if bg else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w:.2f} {h:.2f}" width="{w:.0f}" height="{h:.0f}">'
            f'<title>{title}</title>{b}{lg.svg(pal, nd)}</svg>')


def inline_svg(logo, pal, max_w, max_h, label, pad_frac=0.0, bg=None, nd=2):
    x0, y0, x1, y1 = logo.bounds()
    w, h = x1 - x0, y1 - y0
    p = max(w, h) * pad_frac
    vw, vh = w + 2 * p, h + 2 * p
    s = min(max_w / vw, max_h / vh)
    b = f'<rect x="{x0 - p:.2f}" y="{y0 - p:.2f}" width="{vw:.2f}" height="{vh:.2f}" fill="{bg}"/>' if bg else ""
    return (f'<svg width="{vw * s:.0f}" height="{vh * s:.0f}" viewBox="{x0 - p:.2f} {y0 - p:.2f} {vw:.2f} {vh:.2f}" '
            f'role="img" aria-label="{label}" style="display:block">{b}{logo.svg(pal, nd)}</svg>')


def ring(cx, cy, ro, ri, a0, a1, n=96):
    """Annular sector; angles in degrees clockwise from 12 o'clock."""
    def p(r, a):
        t = math.radians(a)
        return (cx + r * math.sin(t), cy - r * math.cos(t))
    steps = max(4, int(abs(a1 - a0) / 360 * n) + 1)
    outer = [p(ro, a0 + (a1 - a0) * i / steps) for i in range(steps + 1)]
    inner = [p(ri, a1 - (a1 - a0) * i / steps) for i in range(steps + 1)]
    return Polygon(outer + inner)


def pol(cx, cy, r, a):
    t = math.radians(a)
    return (cx + r * math.sin(t), cy - r * math.cos(t))


def seg_line(p, q, w, cap=2):
    return LineString([p, q]).buffer(w / 2, cap_style=cap, join_style=2)


def circle(cx, cy, r, res=64):
    return Point(cx, cy).buffer(r, resolution=res)


def sticker_shape(logo, offset, close=None):
    solid = logo.solid()
    x0, y0, x1, y1 = solid.bounds
    close = close if close is not None else offset * 3.2
    g = solid.buffer(close, resolution=24).buffer(-close + offset, resolution=24)
    return g.simplify(0.15)


def sticker_svg(logo, pal, base, max_w, max_h, label, offset_frac=0.07, shadow="#000000"):
    x0, y0, x1, y1 = logo.bounds(include_soft=False)
    off = max(x1 - x0, y1 - y0) * offset_frac
    off = min(off, (y1 - y0) * 0.22)
    sh = sticker_shape(logo, off)
    bx0, by0, bx1, by1 = sh.bounds
    w, h = bx1 - bx0, by1 - by0
    p = max(w, h) * 0.04
    vx, vy, vw, vh = bx0 - p, by0 - p, w + 2 * p, h + 2 * p
    s = min(max_w / vw, max_h / vh)
    dsx, dsy = max(w, h) * 0.006, max(w, h) * 0.012
    shadow_g = affinity.translate(sh, dsx, dsy)
    pal2 = dict(pal); pal2["paper"] = base
    return (f'<svg width="{vw * s:.0f}" height="{vh * s:.0f}" viewBox="{vx:.1f} {vy:.1f} {vw:.1f} {vh:.1f}" role="img" '
            f'aria-label="{label}" style="display:block">'
            f'<path d="{path_d(shadow_g, 1)}" fill="{shadow}" fill-opacity="0.38"/>'
            f'<path d="{path_d(sh, 1)}" fill="{base}"/>{logo.svg(pal2, 1)}</svg>')
