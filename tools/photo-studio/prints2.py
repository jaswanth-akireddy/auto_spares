import numpy as np, cv2
import logo

def full_print_mask(rgb):
    h, w = rgb.shape[:2]; m = min(h, w)
    H, S, V = logo.hue_deg(rgb)
    cand = ((S > 38) & (V > 25) & (((H >= 205) & (H <= 292)) | (H >= 292) | (H <= 10))).astype(np.uint8)
    dt = cv2.distanceTransform(cand, cv2.DIST_L2, 3)
    T = max(8.0, 0.02 * m)
    core = (dt > T).astype(np.uint8)
    k = int(2 * T + 1)
    P = cv2.dilate(core, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k))) & cand   # thick coloured product bodies
    lc = (cand & (1 - P)).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(lc, 8)
    dt2 = cv2.distanceTransform(lc, cv2.DIST_L2, 3)
    thick = np.zeros(n, np.float32); np.maximum.at(thick, lab.ravel(), dt2.ravel())
    area = st[:, cv2.CC_STAT_AREA].astype(np.float32)
    ok = (thick <= 0.02 * m) & (area <= 0.01 * h * w) & (area >= 4); ok[0] = False
    cores = ok[lab].astype(np.uint8)
    # dark text strokes next to the coloured parts of each print
    g = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
    kk = max(9, int(0.016 * m) | 1)
    bh = cv2.morphologyEx(g, cv2.MORPH_BLACKHAT, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (kk, kk)))
    near = cv2.dilate(cores, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (int(0.05 * m) | 1, int(0.05 * m) | 1))) > 0
    paper_bg = cv2.medianBlur(g, max(3, int(0.03 * m) | 1)) > 150
    strokes = (bh > 18) & near & paper_bg & (P == 0)
    mask = (cores > 0) | strokes
    mask = cv2.dilate(mask.astype(np.uint8) * 255, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7)))
    # never touch thick coloured product bodies
    mask[cv2.dilate(core, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k))) > 0] = 0
    return mask
