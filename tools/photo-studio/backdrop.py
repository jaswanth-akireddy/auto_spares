import numpy as np, cv2
import cut, logo

def expanded_prints(rgb):
    h, w = rgb.shape[:2]; m = min(h, w)
    H, S, V = logo.hue_deg(rgb)
    cand = ((S > 38) & (V > 25) & (((H >= 205) & (H <= 292)) | (H >= 292) | (H <= 10))).astype(np.uint8)
    dt = cv2.distanceTransform(cand, cv2.DIST_L2, 3)
    T = max(8.0, 0.02 * m)
    core = (dt > T).astype(np.uint8)
    k = int(2 * T + 1)
    P = cv2.dilate(core, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k))) & cand
    lc = (cand & (1 - P)).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(lc, 8)
    dt2 = cv2.distanceTransform(lc, cv2.DIST_L2, 3)
    thick = np.zeros(n, np.float32); np.maximum.at(thick, lab.ravel(), dt2.ravel())
    area = st[:, cv2.CC_STAT_AREA].astype(np.float32)
    ok = (thick <= 0.02 * m) & (area <= 0.01 * h * w) & (area >= 4); ok[0] = False
    core_prints = ok[lab].astype(np.uint8) * 255
    # grow into the dark anti-aliased outlines of the prints
    grown = cv2.dilate(core_prints, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (13, 13)))
    return core_prints, grown

def is_backdrop(core_prints):
    h, w = core_prints.shape
    cov = (core_prints > 0).mean()
    q = [core_prints[:h // 2, :w // 2], core_prints[:h // 2, w // 2:], core_prints[h // 2:, :w // 2], core_prints[h // 2:, w // 2:]]
    quads = sum((x > 0).mean() > 0.01 for x in q)
    return cov > 0.025 and quads >= 3

def smooth_fill(rgb, mask, valid=None):
    """Fill masked pixels from surrounding unmasked pixels by normalized convolution at two scales."""
    f = rgb.astype(np.float32)
    keep = (mask == 0).astype(np.float32)
    if valid is not None:
        keep = keep * valid.astype(np.float32)
    out = f.copy()
    for s in (6, 18, 50):
        num = cv2.GaussianBlur(f * keep[..., None], (0, 0), s)
        den = cv2.GaussianBlur(keep, (0, 0), s)[..., None]
        est = num / np.maximum(den, 1e-4)
        need = (mask > 0)[..., None] & (den > 0.02)
        out = np.where(need, est, out)
        f = np.where((mask > 0)[..., None] & (den > 0.02), est, f)
        keep = np.maximum(keep, ((mask > 0) & (den[..., 0] > 0.02)).astype(np.float32) * 0.5)
    return np.clip(out, 0, 255).astype(np.uint8)

def cut_backdrop(rgb):
    core_prints, grown = expanded_prints(rgb)
    # protect the product: matte on a quick clean, eroded core
    quick = smooth_fill(rgb, grown)
    a0 = cut.raw_matte(quick)
    prod_core = cv2.erode((a0 > 0.6).astype(np.uint8), np.ones((9, 9), np.uint8)) > 0
    mask = ((grown > 0) & ~prod_core).astype(np.uint8) * 255
    mask = np.maximum(mask, core_prints * (~prod_core))  # colour cores outside the product core always go
    clean = smooth_fill(rgb, mask, valid=~prod_core)
    a = cut.refine(clean, cut.raw_matte(clean))
    # backdrop field from pixels outside the object
    out_bg = (a < 0.2).astype(np.float32)
    num = cv2.GaussianBlur(clean.astype(np.float32) * out_bg[..., None], (0, 0), 40)
    den = cv2.GaussianBlur(out_bg, (0, 0), 40)[..., None]
    field = num / np.maximum(den, 1e-3)
    lab_c = cv2.cvtColor(clean, cv2.COLOR_RGB2LAB).astype(np.float32)
    lab_f = cv2.cvtColor(np.clip(field, 0, 255).astype(np.uint8), cv2.COLOR_RGB2LAB).astype(np.float32)
    dE = np.sqrt(((lab_c - lab_f) ** 2).sum(-1))
    g = cv2.cvtColor(clean, cv2.COLOR_RGB2GRAY).astype(np.float32)
    std = np.sqrt(np.maximum(cv2.GaussianBlur(g * g, (0, 0), 3) - cv2.GaussianBlur(g, (0, 0), 3) ** 2, 0))
    bgl = ((dE < 9) & (std < 6) & (a > 0.5)).astype(np.uint8)
    tot = (a > 0.5).sum()
    n, lab, st, _ = cv2.connectedComponentsWithStats(bgl, 4)
    if n > 1:
        area = st[:, cv2.CC_STAT_AREA]
        bad = (area > 30) & (area < 0.3 * tot); bad[0] = False
        kill = cv2.dilate(bad[lab].astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
        a = a * (~kill)
    M = (a > 0.5).astype(np.uint8)
    M = cv2.morphologyEx(M, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(M, 8)
    if n > 1:
        area = st[:, cv2.CC_STAT_AREA].astype(np.float32)
        bad = area < 0.01 * area[1:].max(); bad[0] = False
        a = a * cv2.dilate(((~bad[lab]) & (M > 0)).astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool)
    a = cv2.GaussianBlur(a.astype(np.float32), (3, 3), 0)
    return clean, a
