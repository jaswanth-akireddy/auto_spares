"""Build the logo-concepts design canvas: four boards, each around the rev limiter idea."""
import json, os, sys
sys.path.insert(0, "/home/claude/logo2")
from lockups import *

OUT = "/home/claude/work/logo/project"
FONT_LINK = '<link href="https://fonts.googleapis.com/css2?family=Anton&amp;family=Work+Sans:wght@400;500;600&amp;display=swap" rel="stylesheet">'


def inline(inner_wh, w, h, label):
    inner, iw, ih = inner_wh
    return (f'<svg width="{w:.0f}" height="{h:.0f}" viewBox="0 0 {iw:.1f} {ih:.1f}" role="img" aria-label="{label}" '
            f'preserveAspectRatio="xMidYMid meet" style="display:block">{inner}</svg>')


def fit(inner_wh, max_w, max_h, label):
    inner, iw, ih = inner_wh
    s = min(max_w / iw, max_h / ih)
    return inline(inner_wh, iw * s, ih * s, label)


def board(cfg):
    name = cfg["name"]
    lab = f"Red Line Automotives {name} logo"
    hero = fit(cfg["primary"](), 860, cfg.get("hero_h", 230), lab)
    ph = cfg.get("panel_h", 120)
    rev = fit(cfg["reversed"](), 330, ph, lab + " reversed")
    onred = fit(cfg["onred"](), 330, ph, lab + " on red")
    icon = cfg["icon"]
    small = cfg.get("icon_small", icon)
    sizes = "".join(
        f'<div style="display:flex;flex-direction:column;align-items:center;gap:8px">'
        f'{inline((icon(s) if s > 40 else small(s)), s, s, lab + " icon")}'
        f'<span style="font-size:11px;color:#555555">{s}px</span></div>'
        for s in (112, 56, 32, 16))
    header_logo = fit(cfg["header"](), 230, 46, lab)
    avatar = inline(cfg["avatar"](), 92, 92, lab + " avatar")
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Logo concept: {name}</title>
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
<div style="width:1200px;height:900px;box-sizing:border-box;display:flex;flex-direction:column;background:#F2EEE6;font-family:'Work Sans',sans-serif;color:#1F1F1F">
<div style="height:470px;display:flex;flex-direction:column;justify-content:space-between;padding:30px 44px 28px;box-sizing:border-box">
<div style="display:flex;justify-content:space-between;align-items:baseline">
<span style="font-weight:600;font-size:13px;letter-spacing:0.18em;text-transform:uppercase">{cfg["num"]} · {name}</span>
<span style="font-size:13px;color:#555555">{cfg["tag"]}</span>
</div>
<div style="display:flex;justify-content:center;align-items:center;flex:1">{hero}</div>
<p style="margin:0;max-width:820px;font-size:16px;line-height:1.5">{cfg["story"]}</p>
</div>
<div style="height:250px;display:flex">
<div style="flex:1;background:#1F1F1F;display:flex;align-items:center;justify-content:center">{rev}</div>
<div style="flex:1;background:#C8102E;display:flex;align-items:center;justify-content:center">{onred}</div>
<div style="flex:1;background:#FFFFFF;display:flex;align-items:flex-end;justify-content:center;gap:22px;padding-bottom:42px;box-sizing:border-box">{sizes}</div>
</div>
<div style="height:180px;display:flex;align-items:center;gap:36px;padding:0 44px;box-sizing:border-box;background:#E6E0D4">
<div style="flex:1;height:84px;background:#FFFFFF;display:flex;align-items:center;justify-content:space-between;padding:0 26px;box-sizing:border-box;box-shadow:0 1px 0 #CFC8BA">
{header_logo}
<nav style="display:flex;gap:26px;font-size:14px;font-weight:500"><a href="#" style="color:#1F1F1F;text-decoration:none">Spark plugs</a><a href="#" style="color:#1F1F1F;text-decoration:none">Downpipes</a><a href="#" style="color:#1F1F1F;text-decoration:none">Air filters</a><a href="#" style="color:#C8102E;text-decoration:none">Cart (0)</a></nav>
</div>
<div style="display:flex;align-items:center;gap:14px">
<div style="width:92px;height:92px;border-radius:50%;overflow:hidden;box-shadow:0 0 0 3px #FFFFFF,0 0 0 5px #C8102E">{avatar}</div>
<div style="display:flex;flex-direction:column;gap:3px"><span style="font-weight:600;font-size:15px">redlineautomotives</span><span style="font-size:13px;color:#4A4A4A">Car parts · fitted on camera</span></div>
</div>
</div>
</div>
</x-dc>
<script type="text/x-dc" data-dc-script data-props='{{"$preview":{{"width":1200,"height":900}}}}'>
class Component extends DCLogic {{
renderVals() {{
return {{}};
}}
}}
</script>
</body>
</html>
'''


def sq(fn):
    return lambda s=200: (fn(), 200, 200)


def avatar_of(fn, bg):
    def f():
        inner, w, h = fn()
        s = 0.7
        return (f'<rect width="200" height="200" fill="{bg}"/><g transform="translate({100 - 100 * s},{100 - 100 * s + 4}) scale({s})">{inner}</g>', 200, 200)
    return f


C = {}
C["Main.dc.html"] = dict(
    num="1", name="Needle", tag="Recommended",
    story="The needle sits exactly where the dial turns red: the rev limiter, the most revs the engine is allowed. "
          "That's the name, drawn. Black up to the line, red past it, and the needle parked right on it.",
    primary=lambda: needle_lockup(),
    reversed=lambda: needle_lockup(BONE, RED, INK),
    onred=lambda: needle_lockup(BONE, INK, RED),
    header=lambda: needle_lockup(),
    icon=lambda s=200: (needle_mark(INK, RED, True, BONE), 200, 200),
    icon_small=lambda s=200: (needle_mark(INK, RED, False, BONE), 200, 200),
    avatar=lambda: (f'<rect width="200" height="200" fill="{INK}"/><g transform="translate(30,40) scale(0.70)">{needle_mark(BONE, RED, True, None, INK)}</g>', 200, 200),
)
C["Upshift.dc.html"] = dict(
    num="2", name="Upshift", tag="Datalog trace",
    story="A rev graph from a hard pull: every gear climbs until it hits the limiter, gets cut flat, and drops on the upshift. "
          "The red bar is the limiter, running over the whole name.",
    primary=lambda: shift_lockup(uid="u1"),
    reversed=lambda: shift_lockup(BONE, RED, INK, uid="u2"),
    onred=lambda: shift_lockup(BONE, INK, RED, uid="u3"),
    header=lambda: shift_lockup(uid="u4"),
    icon=lambda s=200: (f'<rect width="200" height="200" fill="{BONE}"/>' + shift_mark(uid=f"ui{s}"), 200, 200),
    avatar=lambda: (f'<rect width="200" height="200" fill="{INK}"/><g transform="translate(30,34) scale(0.7)">{shift_mark(BONE, RED, uid="ua")}</g>', 200, 200),
)
C["Monogram.dc.html"] = dict(
    num="3", name="R-Needle", tag="Monogram",
    story="An R built from a gauge: the bowl is the dial sweeping round into the red, and the leg is the needle, pivoting on its hub. "
          "Works as a stamp on parts boxes and as a favicon.",
    primary=lambda: r_lockup(),
    reversed=lambda: r_lockup(BONE, RED, INK),
    onred=lambda: r_lockup(BONE, INK, RED),
    header=lambda: r_lockup(),
    icon=lambda s=200: (f'<rect width="200" height="200" fill="{BONE}"/><g transform="translate(14,14) scale(0.86)">{r_mark(INK, RED, None, BONE)}</g>', 200, 200),
    avatar=lambda: (f'<rect width="200" height="200" fill="{INK}"/><g transform="translate(36,34) scale(0.66)">{r_mark(BONE, RED, None, INK)}</g>', 200, 200),
)
C["Badge.dc.html"] = dict(
    num="4", name="Gauge badge", tag="Merch and stickers", hero_h=270, panel_h=180,
    story="The needle gauge set in a round badge, like a dial face, with the name around the bezel. "
          "Made for stickers, T-shirts and caps; pairs with logo 1, which stays the main logo.",
    primary=lambda: emblem(uid="b1"),
    reversed=lambda: emblem(INK, RED, BONE, uid="b2"),
    onred=lambda: emblem(INK, RED, BONE, uid="b3"),
    header=lambda: needle_lockup(),
    icon=lambda s=200: emblem(uid=f"bi{s}"),
    icon_small=lambda s=200: (needle_mark(INK, RED, False, BONE), 200, 200),
    avatar=lambda: (f'<rect width="400" height="400" fill="{BONE}"/>' + emblem(uid="ba")[0], 400, 400),
)

if __name__ == "__main__":
    for old in ("TheLine.dc.html", "Crest.dc.html", "Slash.dc.html"):
        p = os.path.join(OUT, old)
        if os.path.exists(p):
            os.remove(p)
    order = list(C)
    boards = {}
    pos = [(0, 0), (1280, 0), (0, 1020), (1280, 1020)]
    for (fname, cfg), (x, y) in zip(C.items(), pos):
        open(os.path.join(OUT, fname), "w").write(board(cfg))
        boards[fname] = {"x": x, "y": y, "w": 1200, "h": 900, "title": f'{cfg["num"]} · {cfg["name"]}: {cfg["tag"]}'}
    canvas = {"v": 3, "createdOnFiles": {"v": 1, "at": "2026-12-07T17:05:02Z"},
              "title": "Red Line Automotives: logo concepts", "launch": {"view": "canvas"}, "pages": [],
              "boards": boards, "order": order,
              "notes": {"t": {"x": 0, "y": -300, "text": "Red Line Automotives · logo concepts built on the rev limiter", "kind": "title1", "maxW": 2480}},
              "designSystems": []}
    json.dump(canvas, open(os.path.join(OUT, "canvas.json"), "w"))
    print("ok", os.listdir(OUT))
