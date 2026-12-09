import sys, os, glob, json
import numpy as np, cv2
from PIL import Image
sys.path.insert(0, '/home/claude/studio')
import compose
OUT = '/home/claude/photos/out'
def fix(png, dry=False):
    im = np.array(Image.open(png).convert('RGBA'))
    rgb, a = im[..., :3], im[..., 3].astype(np.float32) / 255
    hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV_FULL)
    H = hsv[..., 0].astype(np.float32) * 360 / 256; S = hsv[..., 1]; V = hsv[..., 2]
    logo = (((H >= 305) & (H <= 348) & (S > 70) & (V > 110)) | ((H >= 235) & (H <= 265) & (S > 110) & (V > 55) & (V < 150))) & (a > 0.3)
    logo = logo.astype(np.uint8)
    M = (a > 0.5).astype(np.uint8)
    edge = (M - cv2.erode(M, np.ones((25, 25), np.uint8))) > 0
    n, lab, st, _ = cv2.connectedComponentsWithStats(cv2.dilate(logo, np.ones((3, 3), np.uint8)), 8)
    tot = max(1, M.sum()); kill = np.zeros(a.shape, bool); hit = 0
    for i in range(1, n):
        comp = lab == i
        ar = st[i, cv2.CC_STAT_AREA]
        if ar < 30 or ar > 0.015 * tot: continue
        if (comp & edge).sum() < 0.3 * ar: continue
        kill |= comp; hit += 1
    if not hit or dry:
        return hit
    kill = cv2.dilate(kill.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
    a2 = a * (~kill)
    im[..., 3] = (a2 * 255 + .5).astype(np.uint8)
    Image.fromarray(im, 'RGBA').save(png, compress_level=1)
    F = rgb.astype(np.float32) / 255
    ys, xs = np.where(a2 > 0.02)
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    out, used, sc = compose.place(compose.enhance(F[y0:y1, x0:x1], a2[y0:y1, x0:x1]), a2[y0:y1, x0:x1], size=2048, use_sr=True)
    Image.fromarray((np.clip(out, 0, 1) * 255 + .5).astype(np.uint8)).save(png.replace('.cut.png', '.jpg'), quality=90, subsampling=0, optimize=True, progressive=True)
    return hit
if __name__ == '__main__':
    files = sys.argv[1:] or sorted(glob.glob(f'{OUT}/*.cut.png'))
    dry = os.environ.get('DRY') == '1'
    for f in files:
        h = fix(f, dry)
        if h: print(os.path.basename(f), h, flush=True)
