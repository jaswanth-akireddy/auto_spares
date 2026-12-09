"""Clean the backdrop of a banner-derived car photo while leaving the car untouched.
Coloured or dark marks (brand stripes, banner text, labels) outside a generous car mask are
filled by LaMa from the surrounding white backdrop; extra boxes (plates, labels) are filled too.
Usage: python3 bgclean.py in.jpg out.jpg [x0,y0,x1,y1 ...]"""
import os, sys
import numpy as np, cv2
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cut, lib


def car_mask(rgb):
    a = cut.refine(rgb, cut.raw_matte(rgb))
    m = (a > 0.3).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(m, 8)
    if n > 1:
        areas = st[1:, cv2.CC_STAT_AREA]
        big = areas.max()
        keep = np.zeros(n, bool)
        keep[1:] = areas > 0.15 * big
        m = keep[lab].astype(np.uint8)
    # fill enclosed holes (windows, grille) so the car body is never touched
    ff = m.copy() * 255
    h, w = m.shape
    fl = np.zeros((h + 2, w + 2), np.uint8)
    cv2.floodFill(ff, fl, (0, 0), 128)
    m = ((ff == 255) | (ff == 0)).astype(np.uint8)
    return m


def bgclean(rgb, boxes=(), ring=0.025):
    H, W = rgb.shape[:2]
    car = car_mask(rgb)
    d = max(3, int(ring * max(H, W)))
    carD = cv2.dilate(car, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * d + 1, 2 * d + 1)))
    lab = cv2.cvtColor(rgb, cv2.COLOR_RGB2LAB).astype(np.float32)
    L = lab[..., 0] * 100 / 255
    chroma = np.hypot(lab[..., 1] - 128, lab[..., 2] - 128)
    dirty = ((chroma > 7) | (L < 72)).astype(np.uint8)
    dirty = cv2.morphologyEx(dirty, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
    dirty = cv2.dilate(dirty, np.ones((7, 7), np.uint8))
    dirty[carD > 0] = 0
    for (x0, y0, x1, y1) in boxes:
        dirty[int(y0 * H):int(y1 * H), int(x0 * W):int(x1 * W)] = 1
    mask = (dirty > 0).astype(np.uint8) * 255
    if not mask.any():
        return rgb, 0.0
    bgr = cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR)
    out = lib.inpaint(bgr, mask, max_side=int(os.environ.get('RL_LAMA', '1024')))
    return cv2.cvtColor(out, cv2.COLOR_BGR2RGB), float(mask.mean() / 255)


if __name__ == '__main__':
    src, dst = sys.argv[1], sys.argv[2]
    boxes = [tuple(float(v) for v in b.split(',')) for b in sys.argv[3:]]
    rgb = np.array(Image.open(src).convert('RGB'))
    out, frac = bgclean(rgb, boxes)
    Image.fromarray(out).save(dst, quality=90, subsampling=0, optimize=True, progressive=True)
    print(os.path.basename(dst), f'{frac:.3f}')


def whiteout(rgb, ring=0.008, feather=0.004):
    """Keep the car (plus a thin ring) and turn everything else pure white."""
    H, W = rgb.shape[:2]
    car = car_mask(rgb)
    d = max(2, int(ring * max(H, W)))
    keep = cv2.dilate(car, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * d + 1, 2 * d + 1))).astype(np.float32)
    s = max(1.0, feather * max(H, W))
    w = cv2.GaussianBlur(keep, (0, 0), s)[..., None]
    out = rgb.astype(np.float32) * w + 255.0 * (1 - w)
    return np.clip(out + .5, 0, 255).astype(np.uint8)
