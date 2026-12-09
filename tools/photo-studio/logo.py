import numpy as np, cv2

def hue_deg(rgb):
    hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV_FULL)
    return hsv[..., 0].astype(np.float32) * 360 / 256, hsv[..., 1].astype(np.float32), hsv[..., 2].astype(np.float32)

def logo_mark_mask(rgb, max_thick_frac=0.010, max_area_frac=0.006):
    """Small, thin, logo-coloured marks (backdrop prints, watermark text). Returns uint8 mask."""
    h, w = rgb.shape[:2]
    m = min(h, w)
    H, S, V = hue_deg(rgb)
    cand = ((S > 55) & (V > 35) & (((H >= 210) & (H <= 290)) | (H >= 295) | (H <= 8))).astype(np.uint8)
    # separate thick product bodies (e.g. a red spoiler) from thin prints touching them
    dt = cv2.distanceTransform(cand, cv2.DIST_L2, 3)
    T = max(6.0, 0.012 * m)
    core = (dt > T).astype(np.uint8)
    k = int(2 * T + 1)
    P = cv2.dilate(core, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k))) & cand
    lc = (cand & (1 - P)).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(lc, 8)
    if n <= 1:
        return np.zeros((h, w), np.uint8)
    dt2 = cv2.distanceTransform(lc, cv2.DIST_L2, 3)
    thick = np.zeros(n, np.float32)
    np.maximum.at(thick, lab.ravel(), dt2.ravel())
    area = st[:, cv2.CC_STAT_AREA].astype(np.float32)
    ok = (thick <= max_thick_frac * m) & (area <= max_area_frac * h * w) & (area >= 6)
    ok[0] = False
    mask = ok[lab].astype(np.uint8) * 255
    mask = cv2.dilate(mask, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)))
    return mask

def placard_mask(rgb, min_area_frac=0.004, max_area_frac=0.06, aspect=(1.5, 6.5), need_white=False):
    """Large royal-blue rectangles (dealer placards/signs) incl. their white print. Returns (hull_mask, colour_mask)."""
    h, w = rgb.shape[:2]
    H, S, V = hue_deg(rgb)
    blue = ((H >= 215) & (H <= 255) & (S > 110) & (V > 70)).astype(np.uint8)
    blue = cv2.morphologyEx(blue, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_RECT, (9, 9)))
    n, lab, st, _ = cv2.connectedComponentsWithStats(blue, 8)
    hull = np.zeros((h, w), np.uint8)
    for i in range(1, n):
        if st[i, cv2.CC_STAT_AREA] < min_area_frac * h * w:
            continue
        cnt, _ = cv2.findContours((lab == i).astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        c = max(cnt, key=cv2.contourArea)
        rect = cv2.minAreaRect(c)
        ra = rect[1][0] * rect[1][1]
        if ra <= 0:
            continue
        fill = cv2.contourArea(cv2.convexHull(c)) / ra
        rw, rh = max(rect[1]), max(1e-3, min(rect[1]))
        if ra > max_area_frac * h * w or not (aspect[0] <= rw / rh <= aspect[1]):
            continue
        if need_white:
            boxm = np.zeros((h, w), np.uint8); cv2.fillPoly(boxm, [cv2.boxPoints(rect).astype(np.int32)], 1)
            inner = cv2.erode(boxm, np.ones((9, 9), np.uint8))
            wt = (((S < 70) & (V > 150)) & (inner > 0)).astype(np.uint8)
            nw_, lw_, sw_, _ = cv2.connectedComponentsWithStats(wt, 8)
            ba = max(1, boxm.sum())
            strokes = 0
            for k2 in range(1, nw_):
                x_, y_, ww_, hh_, ar_ = sw_[k2]
                if ar_ < 0.02 * ba and ar_ >= 4:
                    sub = (lw_[y_:y_ + hh_, x_:x_ + ww_] == k2)
                    border = cv2.dilate(sub.astype(np.uint8), np.ones((3, 3), np.uint8)) - sub.astype(np.uint8)
                    if (boxm[y_:y_ + hh_, x_:x_ + ww_][border > 0] > 0).all() and (inner[y_:y_ + hh_, x_:x_ + ww_][sub] > 0).all():
                        strokes += 1
            if strokes < 6:
                continue
        if fill > 0.80 and st[i, cv2.CC_STAT_AREA] / ra > 0.45:
            box = cv2.boxPoints(rect).astype(np.int32)
            cv2.fillPoly(hull, [box], 255)
    if hull.any():
        hull = cv2.dilate(hull, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (11, 11)))
    # inside the hull, placard colours = blue or near-white or logo colours
    white = ((S < 60) & (V > 150))
    logoc = ((S > 55) & (((H >= 210) & (H <= 290)) | (H >= 295)))
    colour = (hull > 0) & (blue.astype(bool) | white | logoc)
    return hull, (colour.astype(np.uint8) * 255)

def neutralize(rgb, mask, radius=6):
    if not mask.any():
        return rgb
    bgr = cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR)
    out = cv2.inpaint(bgr, mask, radius, cv2.INPAINT_TELEA)
    return cv2.cvtColor(out, cv2.COLOR_BGR2RGB)

def print_mask(rgb):
    """Coloured backdrop prints (thin, small), more sensitive than logo_mark_mask, with an anti-alias halo."""
    h, w = rgb.shape[:2]
    m = min(h, w)
    H, S, V = hue_deg(rgb)
    cand = ((S > 38) & (V > 25) & (((H >= 205) & (H <= 292)) | (H >= 292) | (H <= 10))).astype(np.uint8)
    dt = cv2.distanceTransform(cand, cv2.DIST_L2, 3)
    T = max(6.0, 0.012 * m)
    core = (dt > T).astype(np.uint8)
    k = int(2 * T + 1)
    P = cv2.dilate(core, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k))) & cand
    lc = (cand & (1 - P)).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(lc, 8)
    if n <= 1:
        return np.zeros((h, w), np.uint8)
    dt2 = cv2.distanceTransform(lc, cv2.DIST_L2, 3)
    thick = np.zeros(n, np.float32)
    np.maximum.at(thick, lab.ravel(), dt2.ravel())
    area = st[:, cv2.CC_STAT_AREA].astype(np.float32)
    ok = (thick <= 0.011 * m) & (area <= 0.008 * h * w) & (area >= 4)
    ok[0] = False
    mask = ok[lab].astype(np.uint8) * 255
    mask = cv2.dilate(mask, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7)))
    return mask
