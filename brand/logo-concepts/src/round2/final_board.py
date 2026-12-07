import sys
sys.path.insert(0, "/home/claude/logo2")
import final_logo as F
INK, RED, BONE, WHITE = "#1F1F1F", "#C8102E", "#F2EEE6", "#FFFFFF"
full = F.build(sub=True)
comp = F.build(sub=False)


def wm(b, w, ink=INK, red=RED, label="Red Line Automotives logo"):
    s = F.svg_wordmark(b, ink=ink, red=red, width=w)
    return s.replace('<svg xmlns="http://www.w3.org/2000/svg"', f'<svg role="img" aria-label="{label}" style="display:block"', 1).replace(
        "<title>Red Line Automotives</title>", "")


def icon(size, tile=INK, radius=0.22, circle=False, ticks=True, label="Red Line Automotives icon"):
    if ticks:
        s = F.svg_icon(size=size, tile=tile, radius=radius, circle_tile=circle, pad=0.24 if circle else 0.2)
    else:
        s = F.svg_favicon(size=size)
    return s.replace('<svg xmlns="http://www.w3.org/2000/svg"', f'<svg role="img" aria-label="{label}" style="display:block"', 1).replace(
        "<title>Red Line Automotives</title>", "")


sizes = "".join(
    f'<div style="display:flex;flex-direction:column;align-items:center;gap:8px">{icon(s, ticks=(s > 40))}'
    f'<span style="font-size:12px;color:#555555">{s}px</span></div>' for s in (96, 48, 32, 16))
swatch = lambda c, n, fg: (f'<div style="display:flex;flex-direction:column;gap:6px"><div style="width:84px;height:56px;background:{c};'
                           f'box-shadow:inset 0 0 0 1px rgba(0,0,0,0.12)"></div><span style="font-size:13px;font-weight:600">{n}</span>'
                           f'<span style="font-size:12px;color:#4A4A4A">{c}</span></div>')
html = f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Final logo: Needle-I</title>
<script src="./support.js"></script>
</head>
<body>
<x-dc>
<helmet>
<link href="https://fonts.googleapis.com/css2?family=Work+Sans:wght@400;500;600&amp;display=swap" rel="stylesheet">
<style>
body{{margin:0}}
</style>
</helmet>
<div style="width:1600px;height:1120px;box-sizing:border-box;display:flex;flex-direction:column;background:{BONE};font-family:'Work Sans',sans-serif;color:{INK}">
<div style="height:540px;display:flex;flex-direction:column;justify-content:space-between;padding:34px 56px 30px;box-sizing:border-box">
<div style="display:flex;justify-content:space-between;align-items:baseline">
<span style="font-weight:600;font-size:14px;letter-spacing:0.18em;text-transform:uppercase">Final logo · Needle-I</span>
<span style="font-size:14px;color:#555555">Live in the store header and browser tab</span>
</div>
<div style="display:flex;justify-content:center;align-items:center;flex:1">{wm(full, 1080)}</div>
<p style="margin:0;max-width:980px;font-size:17px;line-height:1.5">The I in REDLINE is the rev-counter needle, parked exactly where the scale turns red. Three charcoal ticks before it, two red ticks after it: the rev limiter, drawn into the name.</p>
</div>
<div style="height:320px;display:flex">
<div style="flex:1;background:{INK};display:flex;flex-direction:column;align-items:center;justify-content:center;gap:16px">{wm(full, 300, ink=BONE, label="Logo on dark")}<span style="font-size:12px;color:#B9B2A6">On dark</span></div>
<div style="flex:1;background:{RED};display:flex;flex-direction:column;align-items:center;justify-content:center;gap:16px">{wm(full, 300, ink=WHITE, red=WHITE, label="One-colour logo on red")}<span style="font-size:12px;color:#FFFFFF">One colour, on red</span></div>
<div style="flex:1;background:{WHITE};display:flex;flex-direction:column;align-items:center;justify-content:center;gap:16px">{wm(full, 300, ink=INK, red=INK, label="One-colour black logo")}<span style="font-size:12px;color:#555555">One colour: stickers, engraving</span></div>
<div style="flex:1;background:{WHITE};display:flex;align-items:flex-end;justify-content:center;gap:18px;padding-bottom:58px;box-sizing:border-box;border-left:1px solid #E6E0D4">{sizes}</div>
</div>
<div style="height:260px;display:flex;align-items:center;gap:40px;padding:0 56px;box-sizing:border-box;background:#E6E0D4">
<div style="width:560px;height:84px;background:{BONE};display:flex;align-items:center;justify-content:space-between;padding:0 24px;box-sizing:border-box;box-shadow:0 1px 0 #CFC8BA">
{wm(comp, 190, label="Compact logo in the website header")}
<nav style="display:flex;gap:20px;font-size:14px;font-weight:500"><a href="#" style="color:{INK};text-decoration:none">Home</a><a href="#" style="color:{INK};text-decoration:none">Catalog</a><a href="#" style="color:{INK};text-decoration:none">Contact</a></nav>
</div>
<div style="display:flex;align-items:center;gap:14px">
<div style="width:96px;height:96px;border-radius:50%;overflow:hidden;box-shadow:0 0 0 3px {WHITE},0 0 0 5px {RED}">{icon(96, radius=0, circle=False, label="Instagram profile picture")}</div>
<div style="display:flex;flex-direction:column;gap:3px"><span style="font-weight:600;font-size:15px">redlineautomotives</span><span style="font-size:13px;color:#4A4A4A">Profile picture</span></div>
</div>
<div style="display:flex;gap:16px;margin-left:auto">{swatch(INK, "Charcoal", WHITE)}{swatch(RED, "Red", WHITE)}{swatch(BONE, "Bone", INK)}</div>
</div>
</div>
</x-dc>
<script type="text/x-dc" data-dc-script data-props='{{"$preview":{{"width":1600,"height":1120}}}}'>
class Component extends DCLogic {{
renderVals() {{
return {{}};
}}
}}
</script>
</body>
</html>
'''
open("/home/claude/work/logo/project/FinalLogo.dc.html", "w").write(html)
print(len(html) // 1024, "KB")
