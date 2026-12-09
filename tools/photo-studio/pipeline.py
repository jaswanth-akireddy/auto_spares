import sys, os, json, glob, time
import numpy as np, cv2
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cut, logo, prints2, lamaclean, backdrop, compose

def matte_final(clean, hole_frac=0.3):
    a = cut.refine(clean, cut.raw_matte(clean))
    lab = cv2.cvtColor(clean, cv2.COLOR_RGB2LAB).astype(np.float32)
    L = lab[..., 0]; chroma = np.sqrt((lab[..., 1] - 128) ** 2 + (lab[..., 2] - 128) ** 2)
    std = np.sqrt(np.maximum(cv2.GaussianBlur(L * L, (0, 0), 2.5) - cv2.GaussianBlur(L, (0, 0), 2.5) ** 2, 0))
    M = (a > 0.5).astype(np.uint8)
    nM, labM, stM, _ = cv2.connectedComponentsWithStats(M, 8)
    paperish = ((L > 175) & (chroma < 10) & (std < 4.5) & (M > 0)).astype(np.uint8)
    paperish = cv2.morphologyEx(paperish, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    tot = max(1, M.sum())
    n, lab2, st, cen = cv2.connectedComponentsWithStats(paperish, 4)
    if n > 1:
        kill = np.zeros(n, bool)
        for i in range(1, n):
            ar = st[i, cv2.CC_STAT_AREA]
            if ar < 0.0005 * tot or ar > hole_frac * tot:
                continue
            ys, xs = np.where(lab2 == i)
            parent = np.bincount(labM[ys, xs]).argmax()
            if parent > 0 and ar > 0.6 * stM[parent, cv2.CC_STAT_AREA]:
                continue  # the object itself is light (white part) - keep
            kill[i] = True
        if kill.any():
            a = a * (~(cv2.dilate(kill[lab2].astype(np.uint8), np.ones((5, 5), np.uint8)) > 0))
    M = (a > 0.5).astype(np.uint8)
    n, lab3, st, _ = cv2.connectedComponentsWithStats(M, 8)
    if n > 1:
        area = st[:, cv2.CC_STAT_AREA].astype(np.float32)
        bad = area < 0.01 * area[1:].max(); bad[0] = False
        a = a * (~bad[lab3])
    return cv2.GaussianBlur(a.astype(np.float32), (3, 3), 0)

def remnant_mask(clean):
    """second pass: faint coloured print remnants on light paper"""
    H, S, V = logo.hue_deg(clean)
    col = (S > 22) & (V > 60) & (((H >= 205) & (H <= 292)) | (H >= 292) | (H <= 10))
    g = cv2.cvtColor(clean, cv2.COLOR_RGB2GRAY)
    paper = cv2.medianBlur(g, 31) > 165
    m = (col & paper).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(m, 8)
    h, w = g.shape
    if n > 1:
        ok = st[:, cv2.CC_STAT_AREA] < 0.004 * h * w; ok[0] = False
        m = ok[lab].astype(np.uint8)
    return cv2.dilate(m * 255, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))

def clean_image(rgb, force_backdrop=None, placard=False, boxes=None, wmpoly=None, marks=True):
    """Remove logo prints / placards from a product photo. Returns (clean_rgb, kind)."""
    cp, _ = backdrop.expanded_prints(rgb)
    is_bd = backdrop.is_backdrop(cp) if force_backdrop is None else force_backdrop
    if placard == 'none':
        pc = np.zeros(rgb.shape[:2], np.uint8)
    elif placard:
        hull, pc = logo.placard_mask(rgb, max_area_frac=0.25, aspect=(1.2, 8.0), need_white=True)
    else:
        hull, pc = logo.placard_mask(rgb)
    if not marks:
        pm = np.zeros(rgb.shape[:2], np.uint8)
    elif is_bd:
        pm = prints2.full_print_mask(rgb)
    else:
        pm = logo.logo_mark_mask(rgb)
    mask = cv2.bitwise_or(pm, cv2.dilate(pc, np.ones((7, 7), np.uint8)))
    if wmpoly:
        h0, w0 = mask.shape
        poly = np.zeros((h0, w0), np.uint8)
        cv2.fillPoly(poly, [np.array([[int(x * w0), int(y * h0)] for x, y in wmpoly], np.int32)], 1)
        Hh, Ss, Vv = logo.hue_deg(rgb)
        wm = (poly > 0) & (Ss > 14) & (Vv > 60) & (((Hh >= 195) & (Hh <= 360)) | (Hh <= 8))
        wm = cv2.morphologyEx(wm.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
        mask = np.maximum(mask, cv2.dilate(wm * 255, np.ones((7, 7), np.uint8)))
    if boxes:
        h0, w0 = mask.shape
        for (bx0, by0, bx1, by1) in boxes:
            mask[int(by0 * h0):int(by1 * h0), int(bx0 * w0):int(bx1 * w0)] = 255
    clean = lamaclean.lama_full(rgb, mask, max_side=int(os.environ.get('RL_LAMA', '1024'))) if mask.any() else rgb
    if is_bd:
        rm = remnant_mask(clean)
        if rm.any():
            clean = backdrop.smooth_fill(clean, rm)
    return clean, ('backdrop' if is_bd else 'plain'), pc

def cutout(n, roi=None, excl=None, out_png=None, force_backdrop=None, cache_id=None, placard=False, boxes=None, wmpoly=None, marks=True, solid=False):
    p = glob.glob(os.environ.get('RL_SRC', '/home/claude/photos/in/src') + f'/{n[:4]}.*')[0]
    rgb = cut.load(p)
    H, W = rgb.shape[:2]
    if roi:
        x0, y0, x1, y1 = int(roi[0] * W), int(roi[1] * H), int(roi[2] * W), int(roi[3] * H)
        rgb = rgb[y0:y1, x0:x1].copy()
    cache = os.environ.get('RL_CACHE')
    cid = cache_id or n
    if cache and os.path.exists(f'{cache}/{cid}.clean.png'):
        clean = np.array(Image.open(f'{cache}/{cid}.clean.png').convert('RGB'))
        pc = np.array(Image.open(f'{cache}/{cid}.pc.png'))
        kind = open(f'{cache}/{cid}.kind').read().strip()
    else:
        clean, kind, pc = clean_image(rgb, force_backdrop, placard, boxes, wmpoly, marks)
        if cache and os.environ.get('RL_CACHE_WRITE'):
            Image.fromarray(clean).save(f'{cache}/{cid}.clean.png', compress_level=1)
            Image.fromarray(pc).save(f'{cache}/{cid}.pc.png')
            open(f'{cache}/{cid}.kind', 'w').write(kind)
            return None, 'cached'
    a = matte_final(clean, hole_frac=0.0 if solid else 0.3)
    a = a * (pc == 0)
    if excl:
        h, w = a.shape
        for (ex0, ey0, ex1, ey1) in excl:
            a[int(ey0 * h):int(ey1 * h), int(ex0 * w):int(ex1 * w)] = 0
    if (a > 0.5).sum() < 0.002 * a.size:
        return None, kind
    F = cut.foreground(clean, a)
    ys, xs = np.where(a > 0.02)
    by0, by1, bx0, bx1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    rgba = np.dstack([(F[by0:by1, bx0:bx1] * 255 + .5).astype(np.uint8), (a[by0:by1, bx0:bx1] * 255 + .5).astype(np.uint8)])
    if out_png:
        Image.fromarray(rgba, 'RGBA').save(out_png)
    return rgba, kind
