"""Turn text into SVG path data (outlined type) using HarfBuzz shaping + fontTools outlines."""
import math
import uharfbuzz as hb
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

FONT_DIR = "/home/claude/logo2/fonts/"
_cache = {}


def _font(name):
    if name not in _cache:
        path = FONT_DIR + name
        blob = hb.Blob.from_file_path(path)
        face = hb.Face(blob)
        hbfont = hb.Font(face)
        tt = TTFont(path)
        _cache[name] = (hbfont, tt, tt.getGlyphSet(), tt["head"].unitsPerEm)
    return _cache[name]


def shape(name, text, size, tracking=0.0):
    """Return list of (glyphname, x_units) and total advance in px. tracking in em."""
    hbfont, tt, gs, upem = _font(name)
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    hb.shape(hbfont, buf, {"kern": True, "liga": False})
    order = tt.getGlyphOrder()
    out, x = [], 0
    track_u = tracking * upem
    infos, poss = buf.glyph_infos, buf.glyph_positions
    for i, (info, pos) in enumerate(zip(infos, poss)):
        out.append((order[info.codepoint], x + pos.x_offset))
        x += pos.x_advance
        if i < len(infos) - 1:
            x += track_u
    scale = size / upem
    return out, x * scale


def text_path(name, text, size, x=0.0, y=0.0, tracking=0.0, anchor="start", skew=0.0):
    """SVG path 'd' for text with baseline at y. anchor: start|middle|end. skew in degrees (italicise)."""
    hbfont, tt, gs, upem = _font(name)
    glyphs, width = shape(name, text, size, tracking)
    if anchor == "middle":
        x -= width / 2
    elif anchor == "end":
        x -= width
    s = size / upem
    k = math.tan(math.radians(skew))
    pen = SVGPathPen(gs)
    for gname, gx in glyphs:
        # font units y-up -> svg y-down; skew shifts x by k*height
        t = (s, 0, -k * s * -1 * -1 * 0 + k * s, -s, x + gx * s, y)
        # matrix (a,b,c,d,e,f): x' = a*x + c*y + e ; y' = b*x + d*y + f
        t = (s, 0, k * s, -s, x + gx * s, y)
        gs[gname].draw(TransformPen(pen, t))
    return pen.getCommands(), width


def cap_height(name, size):
    hbfont, tt, gs, upem = _font(name)
    os2 = tt["OS/2"]
    ch = getattr(os2, "sCapHeight", 0) or int(upem * 0.7)
    return ch * size / upem


def text_on_arc(name, text, size, cx, cy, r, center_deg, tracking=0.0, outside=True):
    """Text laid on a circle. center_deg: angle (deg, 0=up, clockwise) of the text's middle.
    outside=True: reads clockwise along the top (baseline on circle r). False: reads along the bottom."""
    hbfont, tt, gs, upem = _font(name)
    glyphs, width = shape(name, text, size, tracking)
    s = size / upem
    hmtx = tt["hmtx"]
    parts = []
    total_ang = width / r  # radians
    for gname, gx in glyphs:
        adv = hmtx[gname][0] * s
        mid = gx * s + adv / 2
        if outside:
            ang = math.radians(center_deg) - total_ang / 2 + mid / r
            px = cx + r * math.sin(ang)
            py = cy - r * math.cos(ang)
            rot = math.degrees(ang)
        else:
            ang = math.radians(center_deg) + total_ang / 2 - mid / r
            px = cx + r * math.sin(ang)
            py = cy - r * math.cos(ang)
            rot = math.degrees(ang) + 180
        pen = SVGPathPen(gs)
        # glyph local: center x at 0, baseline at 0
        c, si = math.cos(math.radians(rot)), math.sin(math.radians(rot))
        # local (u,v) svg coords -> rotate -> translate. u = (gx_font*s - adv/2), v = -y_font*s
        # combined: x' = c*u - si*v + px ; y' = si*u + c*v + py
        # u = s*X - adv/2 ; v = -s*Y
        a = c * s
        b = si * s
        cc = si * s      # coefficient on Y for x': -si * (-s)
        d = -c * s
        e = px - c * adv / 2
        f = py - si * adv / 2
        gs[gname].draw(TransformPen(pen, (a, b, cc, d, e, f)))
        parts.append(pen.getCommands())
    return " ".join(parts)
