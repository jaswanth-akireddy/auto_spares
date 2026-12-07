"""Full logo lockups (mark + outlined wordmark). Each returns (svg_inner, width, height) at origin."""
from marks import *
from textpath import text_path, cap_height, shape, text_on_arc

ANTON = "Anton-Regular.ttf"
BC_SEMI = "BarlowCondensed-SemiBold.ttf"
BC_BOLD = "BarlowCondensed-Bold.ttf"
BC_BLACK_I = "BarlowCondensed-BlackItalic.ttf"
BC_XB_I = "BarlowCondensed-ExtraBoldItalic.ttf"


def wordmark(cap, color, sub_color, main_font=ANTON, sub_font=BC_SEMI, main="RED LINE",
             sub="AUTOMOTIVES", sub_ratio=0.25, gap_ratio=0.2, skew=0.0, main_track=0.01, x=0, y=0):
    size = cap / (cap_height(main_font, 1))
    d, W = text_path(main_font, main, size, x, y + cap, tracking=main_track, skew=skew)
    out = [f'<path d="{d}" fill="{color}"/>']
    H = cap
    if sub:
        scap = cap * sub_ratio
        ssize = scap / cap_height(sub_font, 1)
        _, w0 = shape(sub_font, sub, ssize, 0)
        n = len(sub)
        tr = (W - w0) / (n - 1) / ssize
        sy = y + cap + cap * gap_ratio + scap
        # italic main: shift sub left so the slants line up
        import math
        sx = x - math.tan(math.radians(skew)) * (cap * gap_ratio + scap) if skew else x
        d2, _ = text_path(sub_font, sub, ssize, sx, sy, tracking=tr, skew=skew)
        out.append(f'<path d="{d2}" fill="{sub_color}"/>')
        H = sy - y
    return "\n".join(out), W, H


def needle_lockup(ink=INK, red=RED, paper=BONE, stacked=False, detail=True):
    cap = 100
    wm, W, H = wordmark(cap, ink, ink)
    icon_h = H * 1.18
    s = icon_h / 200
    if stacked:
        iw = icon_h * 1.25
        si = iw / 200
        icon = f'<g transform="translate({(W - iw) / 2:.2f},0) scale({si:.4f})">{needle_mark(ink, red, detail, None, paper)}</g>'
        wm2, W2, H2 = wordmark(cap, ink, ink, y=iw + 24)
        return icon + wm2, W, iw + 24 + H2
    gap = 36
    icon = f'<g transform="translate(0,{(H - icon_h) / 2:.2f}) scale({s:.4f})">{needle_mark(ink, red, detail, None, paper)}</g>'
    wm, W, H = wordmark(cap, ink, ink, x=icon_h + gap)
    return icon + wm, icon_h + gap + W, H


def shift_lockup(ink=INK, red=RED, paper=BONE, uid="sl"):
    """Red limiter bar runs over the whole lockup; the RPM trace climbs into it, the name sits under it."""
    cap = 100
    skew = 11
    bar_h = 22
    gap = 26
    wm_y = bar_h + gap
    trace_w = 250
    wm, W, H = wordmark(cap, ink, ink, main_font=BC_BLACK_I, sub_font="BarlowCondensed-BoldItalic.ttf", skew=0, sub_ratio=0.26,
                        gap_ratio=0.2, x=trace_w + 34, y=wm_y, main_track=0.02)
    total_w = trace_w + 34 + W + cap * 0.14  # italic overhang
    total_h = wm_y + H
    lim = bar_h
    base = total_h
    span = base - lim
    x0 = 9
    xs = [x0 + (trace_w - x0) * f for f in (0.30, 0.64, 1.0)]
    drops = [lim + span * 0.55, lim + span * 0.38, None]
    # the trace stays in its own column, left of the name
    tr = shift_trace(ink, lim, x0=x0, y0=base - 8, stroke=21, uid=uid, gears=list(zip(xs, drops)),
                     xmax=trace_w + 4, ymax=total_h)
    bar = f'<rect x="0" y="0" width="{total_w:.1f}" height="{bar_h}" fill="{red}"/>'
    return tr + bar + wm, total_w, total_h


def r_lockup(ink=INK, red=RED, paper=BONE):
    cap = 100
    wm0, W, H = wordmark(cap, ink, ink)
    icon_h = H
    gap = 30
    icon = f'<g transform="scale({icon_h / 200:.4f})">{r_mark(ink, red, None, paper)}</g>'
    # thin divider
    div = f'<rect x="{icon_h + gap - 2:.1f}" y="0" width="5" height="{H:.1f}" fill="{red}"/>'
    wm, W, H = wordmark(cap, ink, ink, x=icon_h + gap * 2 + 4)
    return icon + div + wm, icon_h + gap * 2 + 4 + W, H


def emblem(ink=INK, red=RED, paper=BONE, uid="em"):
    """Round gauge badge for stickers, merch and the Instagram avatar. 400x400."""
    c = 200
    R = 196
    parts = [f'<circle cx="{c}" cy="{c}" r="{R}" fill="{ink}"/>',
             f'<circle cx="{c}" cy="{c}" r="{R - 62}" fill="{paper}"/>',
             f'<circle cx="{c}" cy="{c}" r="{R - 10}" fill="none" stroke="{paper}" stroke-width="2.5"/>']
    # ring text
    size = 32
    ch = cap_height(BC_BOLD, size)
    rtxt = R - 36 - ch / 2
    parts.append(f'<path d="{text_on_arc(BC_BOLD, "RED LINE AUTOMOTIVES", size, c, c, rtxt, 0, tracking=0.10, outside=True)}" fill="{paper}"/>')
    parts.append(f'<path d="{text_on_arc(BC_BOLD, "EST. 2026  ·  INDIA", 26, c, c, R - 36 + cap_height(BC_BOLD, 26) / 2, 180, tracking=0.2, outside=False)}" fill="{paper}"/>')
    # red dots at the sides
    for a in (-101, 101):
        x, y = pol(c, c, R - 31, a)
        parts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="6" fill="{red}"/>')
    # gauge inside
    gs = 1.22
    parts.append(f'<g transform="translate({c - 100 * gs:.1f},{c - 104 * gs + 6:.1f}) scale({gs})">{needle_mark(ink, red, True, None, paper)}</g>')
    # rpm label
    d, w = text_path(BC_SEMI, "×1000 r/min", 15, c, c + 74, tracking=0.12, anchor="middle")
    parts.append(f'<path d="{d}" fill="{ink}"/>')
    return "\n".join(parts), 400, 400


def place(inner_wh, box_w, box_h, align="center"):
    inner, w, h = inner_wh
    s = min(box_w / w, box_h / h)
    x = (box_w - w * s) / 2 if align == "center" else 0
    y = (box_h - h * s) / 2
    return f'<g transform="translate({x:.2f},{y:.2f}) scale({s:.5f})">{inner}</g>'


def svg_doc(inner, w, h, bg=None, title=None):
    t = f"<title>{title}</title>" if title else ""
    b = f'<rect width="{w}" height="{h}" fill="{bg}"/>' if bg else ""
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w:.1f} {h:.1f}" width="{w:.0f}" height="{h:.0f}">{t}{b}{inner}</svg>'
