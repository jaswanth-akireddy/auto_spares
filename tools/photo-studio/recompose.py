"""Re-run only the studio composite for finished cutouts, using the current compose settings.
Usage: python3 recompose.py id1 id2 ...   (reads OUT/<id>.cut.png, overwrites OUT/<id>.jpg)"""
import os, sys, time
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import compose

OUT = os.environ.get('RL_OUT', '/home/claude/photos/out')

def save(a, dst):
    if a.dtype != np.uint8:
        a = (np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)
    tmp = dst + '.tmp.jpg'
    Image.fromarray(a).save(tmp, quality=90, subsampling=0, optimize=True, progressive=True)
    os.replace(tmp, dst)

t0 = time.time()
for i, cid in enumerate(sys.argv[1:]):
    t = time.time()
    rgba = np.array(Image.open(f'{OUT}/{cid}.cut.png').convert('RGBA'))
    F = rgba[..., :3].astype(np.float32) / 255
    a = rgba[..., 3].astype(np.float32) / 255
    out, used, sc = compose.place(compose.enhance(F, a), a, size=2048, use_sr=True)
    save(out, f'{OUT}/{cid}.jpg')
    print(f'{i + 1}/{len(sys.argv) - 1} {cid} {"sr" if used else ""} {time.time() - t:.1f}s total {time.time() - t0:.0f}s', flush=True)
