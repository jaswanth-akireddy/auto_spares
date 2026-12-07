"""Round 2 · E · Shift Lights: the LED strip from a race steering wheel. It fills left to right as the revs
climb; the last lights are red - shift now, you're on the red line."""
from geo import *

MAIN = "ArchivoX-800.ttf"
SUB = "ArchivoX-600.ttf"
CAP = 100.0


def leds(x0, x1, y, n=9, nred=3, d=None, pill=False):
    pitch = (x1 - x0) / n
    d = d or pitch * 0.62
    ink, red = [], []
    for i in range(n):
        cx = x0 + pitch * (i + 0.5)
        if pill:
            g = box(cx - d * 0.62, y - d * 0.32, cx + d * 0.62, y + d * 0.32).buffer(d * 0.18, resolution=24).buffer(-d * 0.0)
        else:
            g = circle(cx, y, d / 2, 48)
        (red if i >= n - nred else ink).append(g)
    return unary_union(ink), unary_union(red)


def lockup(n=10, nred=3, sub=True, pill=True):
    w = text(MAIN, "RED LINE", CAP, 0, 0, tracking=0.0)
    x0, y0, x1, y1 = w.bounds
    ink, red = leds(x0, x1, -CAP - CAP * 0.34, n=n, nred=nred, d=CAP * 0.2, pill=pill)
    L = Logo().add("ink", w).add("ink", ink).add("red", red)
    if sub:
        scap = CAP * 0.2
        y = CAP * 0.34 + scap
        tr = fit_tracking(SUB, "AUTOMOTIVES", scap, x1 - x0)
        st = text(SUB, "AUTOMOTIVES", scap, 0, y, tracking=tr)
        st = affinity.translate(st, x0 - st.bounds[0], 0)
        L.add("ink", st)
    return L


def icon(n=5, nred=2):
    """A shift-light module: dark rounded tile, a row of lights, the last two red."""
    side = 160.0
    tile = box(0, 0, side, side).buffer(0)
    ink, red = leds(side * 0.12, side * 0.88, side * 0.5, n=n, nred=nred, d=side * 0.15, pill=False)
    # 'RL' under the lights? keep it pure: lights only
    return Logo().add("ink", tile).add("paper", ink).add("red", red)


if __name__ == "__main__":
    pl = PALETTES["light"]
    open("/home/claude/logo2/g1.svg", "w").write(svg_doc(lockup(), pl, pad=24, bg=BONE))
    open("/home/claude/logo2/g2.svg", "w").write(svg_doc(lockup(pill=False, n=9), PALETTES["dark"], pad=24, bg=INK))
    open("/home/claude/logo2/g3.svg", "w").write(svg_doc(icon(), pl, pad=10, bg=BONE))


def module(n=5, nred=2, h=CAP * 0.42, led=0.56, gapf=0.42):
    """Shift-light module: a capsule with a row of lights (y centred at 0, x from 0)."""
    d = h * led
    pitch = d * (1 + gapf)
    w = pitch * n + (h - d)
    cap_ = box(0, -h / 2, w, h / 2)
    cap_ = cap_.buffer(-h * 0.5 + 0.01).buffer(h * 0.5 - 0.01, resolution=32)   # full round ends
    ink, red = [], []
    for i in range(n):
        cx = (h - d) / 2 + pitch * (i + 0.5)
        g = circle(cx, 0, d / 2, 48)
        (red if i >= n - nred else ink).append(g)
    return cap_, unary_union(ink), unary_union(red), w


def module_lockup(n=7, nred=3, place_="top"):
    w = text(MAIN, "RED LINE", CAP, 0, 0, tracking=0.0)
    x0, y0, x1, y1 = w.bounds
    L = Logo()
    if place_ == "top":
        mh = CAP * 0.40
        cap_, ink, red, mw = module(n, nred, h=mh)
        dx = (x0 + x1) / 2 - mw / 2
        dy = -CAP - CAP * 0.2 - mh / 2
        L.add("ink", affinity.translate(cap_, dx, dy))
        L.add("paper", affinity.translate(ink, dx, dy)).add("red", affinity.translate(red, dx, dy))
        L.add("ink", w)
        scap = CAP * 0.2
        y = CAP * 0.34 + scap
        tr = fit_tracking(SUB, "AUTOMOTIVES", scap, x1 - x0)
        st = text(SUB, "AUTOMOTIVES", scap, 0, y, tracking=tr)
        L.add("ink", affinity.translate(st, x0 - st.bounds[0], 0))
    return L
