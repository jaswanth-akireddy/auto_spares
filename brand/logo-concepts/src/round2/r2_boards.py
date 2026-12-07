"""Round 2 boards for the logo canvas."""
import json, os, sys
sys.path.insert(0, "/home/claude/logo2")
from geo import *
import r2_needle as A
import r2_cut as B
import r2_dial as C
import r2_digital as D
import r2_lights as E

OUT = "/home/claude/work/logo/project"
FONT_LINK = '<link href="https://fonts.googleapis.com/css2?family=Work+Sans:wght@400;500;600&amp;display=swap" rel="stylesheet">'
DISPLAY = "#161616"

L_PAL = {"ink": INK, "red": RED, "paper": BONE, "soft": "#E3DDD1"}
D_PAL = {"ink": BONE, "red": RED, "paper": INK, "soft": "#2E2E2E"}
DD_PAL = {"ink": BONE, "red": RED, "paper": DISPLAY, "soft": "#1F1F1F"}   # on the display black
W_PAL = {"ink": INK, "red": RED, "paper": WHITE, "soft": "#E9E5DE"}


def tile_icon(inner, pal_role_tile="ink", pad=0.2, round_=0.0):
    """Wrap a mark in a square tile."""
    x0, y0, x1, y1 = inner.bounds(include_soft=False)
    w, h = x1 - x0, y1 - y0
    side = max(w, h) * (1 + 2 * pad)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    t = box(cx - side / 2, cy - side / 2, cx + side / 2, cy + side / 2)
    if round_:
        r = side * round_
        t = t.buffer(-r).buffer(r, resolution=24)
    return Logo().add(pal_role_tile, t).extend(inner)


def needle_icon(ticks=True):
    m = A.icon(ticks=ticks)
    return m


CONCEPTS = []

# ------------------------------------------------------------------ A
a_word = A.wordmark(style="arc")
a_word_dark = a_word
a_icon_mark = A.icon(ticks=True, style="arc")
a_icon_small = A.icon(ticks=False)
CONCEPTS.append(dict(
    file="R2Needle.dc.html", num="5", name="Needle-I", tag="Wordmark",
    story="The I in REDLINE is the tach needle, swung past upright and parked exactly where the scale turns red. "
          "One letter tells the whole story, and it animates well: the needle sweeps up to the line.",
    hero=(a_word, L_PAL, BONE), hero_box=(900, 250),
    alt=(a_word_dark, D_PAL, INK),
    sticker=(a_word, L_PAL),
    icon=lambda s: (tile_icon(a_icon_mark if s > 40 else a_icon_small, "paper", pad=0.2 if s > 40 else 0.14), D_PAL),
    header=(a_word, W_PAL),
    avatar=(tile_icon(a_icon_mark, "paper", pad=0.3), D_PAL),
))

# ------------------------------------------------------------------ B
b_word = B.tipped_lockup()
b_icon = B.tipped_icon()
CONCEPTS.append(dict(
    file="R2InTheRed.dc.html", num="6", name="In the Red", tag="Type-led",
    story="Each letter is a rev bar, and the top of every one is in the red. Read across the name, the red tips line up "
          "into the red line. Set in Anton, the same typeface as your website's headlines.",
    hero=(b_word, L_PAL, BONE), hero_box=(780, 260),
    alt=(b_word, D_PAL, INK),
    sticker=(b_word, L_PAL),
    icon=lambda s: (b_icon, L_PAL),
    header=(b_word, W_PAL),
    avatar=(b_icon, L_PAL),
))

# ------------------------------------------------------------------ C
c_dial = C.dial()
c_simple = C.dial(simple=True)
c_h = C.horizontal()
CONCEPTS.append(dict(
    file="R2TachType.dc.html", num="7", name="Tach Type", tag="Emblem",
    story="The name is the dial: R-E-D-L-I-N-E stand in for the numbers 0 to 6 on a rev counter. Past the last E "
          "the scale turns red, and the needle sits on the line. Made for stickers, merch and your profile picture.",
    hero=(c_dial, L_PAL, BONE), hero_box=(900, 318),
    alt=(c_dial, L_PAL, "#C8102E"),
    sticker=(c_dial, L_PAL),
    icon=lambda s: ((c_dial if s > 60 else c_simple), L_PAL),
    header=(c_h, W_PAL),
    avatar=(c_dial, L_PAL),
    alt_label="on red",
))

# ------------------------------------------------------------------ D
d_dark = D.lockup(ghost=True)
d_light = D.lockup(ghost=False)
d_icon = D.icon()
CONCEPTS.append(dict(
    file="R2DigitalDash.dc.html", num="8", name="Digital Dash", tag="Retro display",
    story="Lettering built like an 80s digital dashboard, under a bar-graph tach that sweeps up into the red. "
          "Unlit segments glow faintly, like a real display. It animates segment by segment.",
    hero=(d_dark, DD_PAL, DISPLAY), hero_box=(860, 260),
    alt=(d_light, L_PAL, BONE),
    sticker=(d_light, L_PAL),
    icon=lambda s: (d_icon, {"ink": DISPLAY, "red": RED, "paper": BONE, "soft": "#2A2A2A"}),
    header=(d_light, W_PAL),
    avatar=(d_icon, {"ink": DISPLAY, "red": RED, "paper": BONE, "soft": "#2A2A2A"}),
    dark_hero=True,
))

# ------------------------------------------------------------------ E
e_word = E.module_lockup(n=7, nred=3)
e_icon_inner = Logo()
cap_, ink_, red_, mw = E.module(n=5, nred=2, h=60)
e_icon = Logo().add("ink", box(-14, -mw / 2 - 0 + 30 - 30 - 0, mw + 14, mw / 2 + 0)) if False else None
side = mw * 1.22
tile = box(mw / 2 - side / 2, -side / 2, mw / 2 + side / 2, side / 2)
e_icon = Logo().add("ink", tile).add("paper", ink_).add("red", red_)
CONCEPTS.append(dict(
    file="R2ShiftLight.dc.html", num="9", name="Shift Light", tag="Motorsport",
    story="The shift-light strip from a race steering wheel. The lights fill left to right as the revs climb, "
          "and the red ones mean shift now. Simple, and made to light up in your reels.",
    hero=(e_word, L_PAL, BONE), hero_box=(860, 250),
    alt=(e_word, {"ink": BONE, "red": RED, "paper": INK, "soft": "#444"}, INK),
    sticker=(e_word, L_PAL),
    icon=lambda s: (e_icon, L_PAL),
    header=(e_word, W_PAL),
    avatar=(e_icon, L_PAL),
))


def board(c):
    lab = f'Red Line Automotives logo, concept {c["name"]}'
    lg, pal, bg = c["hero"]
    hw, hh = c["hero_box"]
    hero = inline_svg(lg, pal, hw, hh, lab, nd=1)
    dark = c.get("dark_hero")
    fg = BONE if dark else INK
    muted = "#B9B2A6" if dark else "#555555"
    alg, apal, abg = c["alt"]
    alt = inline_svg(alg, apal, 320, 150 if c["num"] != "7" else 200, lab + ", reversed", nd=1)
    slg, spal = c["sticker"]
    stk = sticker_svg(slg, spal, BONE, 320, 170 if c["num"] != "7" else 210, lab + " as a die-cut sticker")
    sizes = ""
    for s in (112, 56, 32, 16):
        ilg, ipal = c["icon"](s)
        sizes += (f'<div style="display:flex;flex-direction:column;align-items:center;gap:8px">'
                  f'{inline_svg(ilg, ipal, s, s, lab + " icon", nd=1)}'
                  f'<span style="font-size:11px;color:#555555">{s}px</span></div>')
    hlg, hpal = c["header"]
    header = inline_svg(hlg, hpal, 250, 50, lab, nd=1)
    avl, avpal = c["avatar"]
    x0, y0, x1, y1 = avl.bounds()
    avatar = inline_svg(avl, avpal, 92, 92, lab + " as a profile picture", nd=1)
    alt_label = c.get("alt_label", "reversed")
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Logo concept {c["num"]}: {c["name"]}</title>
<script src="./support.js"></script>
</head>
<body>
<x-dc>
<helmet>
{FONT_LINK}
<style>
body{{margin:0}}
</style>
</helmet>
<div style="width:1200px;height:1000px;box-sizing:border-box;display:flex;flex-direction:column;background:{bg};font-family:'Work Sans',sans-serif;color:{fg}">
<div style="height:500px;display:flex;flex-direction:column;justify-content:space-between;padding:30px 44px 28px;box-sizing:border-box">
<div style="display:flex;justify-content:space-between;align-items:baseline">
<span style="font-weight:600;font-size:13px;letter-spacing:0.18em;text-transform:uppercase">{c["num"]} · {c["name"]}</span>
<span style="font-size:13px;color:{muted}">{c["tag"]}</span>
</div>
<div style="display:flex;justify-content:center;align-items:center;flex:1">{hero}</div>
<p style="margin:0;max-width:860px;font-size:16px;line-height:1.5">{c["story"]}</p>
</div>
<div style="height:280px;display:flex">
<div style="flex:1;background:{abg};display:flex;flex-direction:column;align-items:center;justify-content:center;gap:14px;position:relative">{alt}</div>
<div style="flex:1;background:#2B2B2B;display:flex;align-items:center;justify-content:center">{stk}</div>
<div style="flex:1;background:#FFFFFF;display:flex;align-items:flex-end;justify-content:center;gap:22px;padding-bottom:46px;box-sizing:border-box">{sizes}</div>
</div>
<div style="height:220px;display:flex;align-items:center;gap:36px;padding:0 44px;box-sizing:border-box;background:#E6E0D4;color:#1F1F1F">
<div style="flex:1;height:88px;background:#FFFFFF;display:flex;align-items:center;justify-content:space-between;padding:0 26px;box-sizing:border-box;box-shadow:0 1px 0 #CFC8BA">
{header}
<nav style="display:flex;gap:24px;font-size:14px;font-weight:500"><a href="#" style="color:#1F1F1F;text-decoration:none">Spark plugs</a><a href="#" style="color:#1F1F1F;text-decoration:none">Downpipes</a><a href="#" style="color:#1F1F1F;text-decoration:none">Air filters</a><a href="#" style="color:#C8102E;text-decoration:none">Cart (0)</a></nav>
</div>
<div style="display:flex;align-items:center;gap:14px">
<div style="width:92px;height:92px;border-radius:50%;overflow:hidden;box-shadow:0 0 0 3px #FFFFFF,0 0 0 5px #C8102E;display:flex;align-items:center;justify-content:center;background:{avpal["ink"] if c["num"] not in ("7",) else BONE}">{avatar}</div>
<div style="display:flex;flex-direction:column;gap:3px"><span style="font-weight:600;font-size:15px">redlineautomotives</span><span style="font-size:13px;color:#4A4A4A">Car parts · fitted on camera</span></div>
</div>
</div>
</div>
</x-dc>
<script type="text/x-dc" data-dc-script data-props='{{"$preview":{{"width":1200,"height":1000}}}}'>
class Component extends DCLogic {{
renderVals() {{
return {{}};
}}
}}
</script>
</body>
</html>
'''


if __name__ == "__main__":
    for c in CONCEPTS:
        html = board(c)
        open(os.path.join(OUT, c["file"]), "w").write(html)
        print(c["file"], len(html) // 1024, "KB")
