import sys, json, os, time
import numpy as np, cv2, onnxruntime as ort
from PIL import Image, ImageOps
from pymatting import estimate_foreground_ml

_isnet = None
def isnet():
    global _isnet
    if _isnet is None:
        so = ort.SessionOptions(); so.intra_op_num_threads = int(os.environ.get('RL_THREADS', '2')); so.enable_cpu_mem_arena = False
        _isnet = ort.InferenceSession(os.environ.get('RL_MODELS', '/home/claude/models') + '/isnet-general-use.onnx', so, providers=['CPUExecutionProvider'])
    return _isnet

def load(path, max_side=2000):
    im = ImageOps.exif_transpose(Image.open(path)).convert('RGB')
    if max(im.size) > max_side:
        s = max_side / max(im.size)
        im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
    return np.array(im)  # RGB

def raw_matte(rgb):
    H, W = rgb.shape[:2]
    x = cv2.resize(rgb, (1024, 1024), interpolation=cv2.INTER_AREA).astype(np.float32) / 255.0
    x = (x - 0.5) / 1.0
    x = x.transpose(2, 0, 1)[None]
    s = isnet()
    o = s.run(None, {s.get_inputs()[0].name: x})[0][0, 0]
    o = (o - o.min()) / (o.max() - o.min() + 1e-8)
    return cv2.resize(o.astype(np.float32), (W, H), interpolation=cv2.INTER_LINEAR)

def refine(rgb, a, keep_largest=True, min_frac=0.02):
    # binarize & clean components
    m = (a > 0.5).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(m, 8)
    if n > 1:
        areas = st[1:, cv2.CC_STAT_AREA]
        big = areas.max()
        keep = np.zeros(n, bool)
        keep[1:] = areas >= big * min_frac
        m = keep[lab].astype(np.uint8)
    # fill holes inside objects that are tiny (noise) but keep real openings
    a2 = a * cv2.dilate(m, np.ones((15, 15), np.uint8)).astype(np.float32)
    # sharpen transition a bit
    a2 = np.clip((a2 - 0.22) / 0.72, 0, 1)
    return a2

def foreground(rgb, a, max_side=1200):
    H, W = a.shape
    s = min(1.0, max_side / max(H, W))
    if s < 1:
        rs = cv2.resize(rgb, (int(W * s), int(H * s)), interpolation=cv2.INTER_AREA)
        As = cv2.resize(a, (int(W * s), int(H * s)), interpolation=cv2.INTER_AREA)
    else:
        rs, As = rgb, a
    F = estimate_foreground_ml(rs.astype(np.float64) / 255.0, As.astype(np.float64))
    if s < 1:
        F = cv2.resize(F.astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC)
        # keep original pixels where fully opaque
        F = np.where(a[..., None] > 0.98, rgb.astype(np.float32) / 255.0, F)
    return np.clip(F, 0, 1).astype(np.float32)

def studio(size):
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32) / size
    r = np.sqrt((xx - 0.5) ** 2 + ((yy - 0.42) * 1.15) ** 2)
    c0 = np.array([247, 247, 245], np.float32) / 255.0
    c1 = np.array([228, 228, 225], np.float32) / 255.0
    t = np.clip(r / 0.75, 0, 1) ** 1.6
    bg = c0 * (1 - t[..., None]) + c1 * t[..., None]
    return bg

def compose(F, a, size=2048, fill=0.80):
    ys, xs = np.where(a > 0.05)
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    Fc, ac = F[y0:y1, x0:x1], a[y0:y1, x0:x1]
    h, w = ac.shape
    sc = min(size * fill / w, size * fill / h)
    nw, nh = max(1, int(round(w * sc))), max(1, int(round(h * sc)))
    interp = cv2.INTER_AREA if sc < 1 else cv2.INTER_LANCZOS4
    Fr = np.clip(cv2.resize(Fc, (nw, nh), interpolation=interp), 0, 1)
    ar = np.clip(cv2.resize(ac, (nw, nh), interpolation=interp), 0, 1)
    bg = studio(size)
    ox = (size - nw) // 2
    oy = int((size - nh) * 0.46)
    # shadows
    A = np.zeros((size, size), np.float32); A[oy:oy + nh, ox:ox + nw] = ar
    drop = cv2.GaussianBlur(np.roll(A, int(size * 0.012), axis=0), (0, 0), size * 0.012) * 0.22
    # contact shadow: ellipse under the bottom of the object
    cs = np.zeros_like(A)
    by = oy + nh
    cv2.ellipse(cs, (size // 2, min(size - 1, by - int(size * 0.004))), (int(nw * 0.42), max(2, int(size * 0.012))), 0, 0, 360, 1.0, -1)
    cs = cv2.GaussianBlur(cs, (0, 0), size * 0.014) * 0.28
    sh = np.clip(drop + cs, 0, 0.45)
    out = bg * (1 - sh[..., None])
    region = out[oy:oy + nh, ox:ox + nw]
    region[:] = Fr * ar[..., None] + region * (1 - ar[..., None])
    return out, sc

def save(out, path, q=92):
    Image.fromarray((np.clip(out, 0, 1) * 255 + 0.5).astype(np.uint8)).save(path, quality=q, subsampling=0, optimize=True, progressive=True)
