"""Round 2 · C · Tach Type: the name is the dial. R-E-D-L-I-N-E stand in for the numerals 0-6 of a
rev counter; past 6 the scale turns red, and the needle is parked on the line."""
from geo import *

NUM = "SairaC-700.ttf"
SUB = "SairaX-600.ttf"
S0, S1 = -112, 112            # sweep for 0..8 (x1000 rpm), degrees clockwise from 12 o'clock


def ang(v):
    return S0 + (S1 - S0) * v / 8.0


REDLINE = 6.5


def dial(R=200.0, letters="REDLINE", face="ink", ring_role="paper", with_text=True, simple=False):
    cx, cy = 0.0, 0.0
    L = Logo()
    L.add(face, circle(cx, cy, R, 128))
    L.add(ring_role, ring(cx, cy, R * 0.955, R * 0.93, 0, 359.99, 256))  # fine bezel line
    tr_o, tr_i = R * 0.86, R * 0.80               # tick band
    # red zone band on the outer track
    L.add("red", ring(cx, cy, R * 0.885, tr_i - R * 0.0, ang(REDLINE), ang(8), 128))
    if not simple:
        for i in range(0, 17):
            v = i / 2
            a = ang(v)
            major = (i % 2 == 0)
            r0 = tr_i - (R * 0.07 if major else 0)
            r1 = tr_o if v < REDLINE else R * 0.885
            w = R * (0.026 if major else 0.014)
            role = "red" if v > REDLINE else ring_role
            if v > REDLINE:
                continue   # ticks inside the red band would vanish; red zone gets bone ticks below
            L.add(role, seg_line(pol(cx, cy, r0, a), pol(cx, cy, r1, a), w))
        # ticks across the red zone, cut out of the band in the face colour so the band reads as a scale
        for v in (7.0, 7.5, 8.0):
            a = ang(v)
            major = v in (7.0, 8.0)
            r0 = tr_i - (R * 0.07 if major else 0)
            L.add("red", seg_line(pol(cx, cy, r0, a), pol(cx, cy, tr_i + 1, a), R * (0.026 if major else 0.014)))
        if with_text:
            cap = R * 0.18
            for i, ch in enumerate(letters):
                a = ang(i)
                px, py = pol(cx, cy, R * 0.60, a)
                g = text(NUM, ch, cap, 0, 0)
                gx0, gy0, gx1, gy1 = g.bounds
                g = affinity.translate(g, px - (gx0 + gx1) / 2, py - (gy0 + gy1) / 2)
                L.add(ring_role, g)
    # needle with counterweight, parked on the red line
    a = ang(REDLINE)
    hw = R * (0.04 if not simple else 0.07)
    tip = pol(cx, cy, R * 0.86, a)
    tail = pol(cx, cy, R * 0.2, a + 180)
    p1, p2 = pol(cx, cy, hw, a - 90), pol(cx, cy, hw, a + 90)
    t1, t2 = pol(tail[0], tail[1], hw * 1.1, a - 90), pol(tail[0], tail[1], hw * 1.1, a + 90)
    L.add("red", Polygon([tip, p2, t2, t1, p1]))
    L.add(ring_role, circle(cx, cy, R * (0.1 if not simple else 0.15)))
    L.add(face, circle(cx, cy, R * (0.035 if not simple else 0.05)))
    if with_text and not simple:
        # the gauge's small print: the store name sits where 'x1000 r/min' would
        scap = R * 0.062
        tr = 0.32
        st = text(SUB, "AUTOMOTIVES", scap, 0, 0, tracking=tr)
        x0, y0, x1, y1 = st.bounds
        st = affinity.translate(st, -(x0 + x1) / 2, R * 0.43 - (y0 + y1) / 2)
        L.add(ring_role, st)
        sm = text(SUB, "x1000 r/min", R * 0.04, 0, 0, tracking=0.15)
        x0, y0, x1, y1 = sm.bounds
        sm = affinity.translate(sm, -(x0 + x1) / 2, R * 0.55 - (y0 + y1) / 2)
        L.add("red", sm)
    return L


if __name__ == "__main__":
    pal = {"ink": INK, "red": RED, "paper": BONE, "soft": "#888"}
    open("/home/claude/logo2/e1.svg", "w").write(svg_doc(dial(), pal, pad=12, bg=BONE))
    open("/home/claude/logo2/e2.svg", "w").write(svg_doc(dial(simple=True), pal, pad=12, bg=BONE))


def horizontal(word_font="SairaC-700.ttf", sub_font="SairaX-600.ttf"):
    """Small-use lockup: the simple dial beside the name."""
    R = 100.0
    d = dial(R=R, simple=True)
    cap = R * 1.05
    gx = R * 1.28
    w = text(word_font, "RED LINE", cap, gx, 0, tracking=0.03)
    x0, y0, x1, y1 = w.bounds
    scap = cap * 0.2
    tr = fit_tracking(sub_font, "AUTOMOTIVES", scap, x1 - x0)
    st = text(sub_font, "AUTOMOTIVES", scap, 0, 0, tracking=tr)
    st = affinity.translate(st, x0 - st.bounds[0], cap * 0.3 + scap)
    block = unary_union([w, st])
    bx0, by0, bx1, by1 = block.bounds
    # centre the text block on the dial
    dy = -((by0 + by1) / 2)
    L = Logo().extend(d)
    L.add("ink", affinity.translate(w, 0, dy)).add("ink", affinity.translate(st, 0, dy))
    return L
