import sys, os, json, glob, time
import numpy as np, cv2, torch
from PIL import Image
torch.set_num_threads(int(os.environ.get('RL_THREADS', '2')))
_sr = None
def sr_model():
    global _sr
    if _sr is None:
        from spandrel import ModelLoader
        _sr = ModelLoader().load_from_file(os.environ.get('RL_MODELS', '/home/claude/models') + '/realesr-general-x4v3.pth').eval()
    return _sr

def sr4(rgb01, tile=384, pad=16):
    """4x super-resolution of float RGB [0,1] HxWx3 with tiling."""
    m = sr_model()
    h, w = rgb01.shape[:2]
    out = np.zeros((h * 4, w * 4, 3), np.float32)
    x = torch.from_numpy(rgb01.transpose(2, 0, 1).copy()).float()[None]
    for ty in range(0, h, tile):
        for tx in range(0, w, tile):
            y0, x0 = max(0, ty - pad), max(0, tx - pad)
            y1, x1 = min(h, ty + tile + pad), min(w, tx + tile + pad)
            with torch.no_grad():
                o = m(x[:, :, y0:y1, x0:x1])[0].permute(1, 2, 0).numpy()
            oy0, ox0 = (ty - y0) * 4, (tx - x0) * 4
            th, tw = min(tile, h - ty) * 4, min(tile, w - tx) * 4
            out[ty * 4:ty * 4 + th, tx * 4:tx * 4 + tw] = o[oy0:oy0 + th, ox0:ox0 + tw]
    return np.clip(out, 0, 1)

def studio(size):
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32) / size
    r = np.sqrt((xx - 0.5) ** 2 + ((yy - 0.40) * 1.1) ** 2)
    c0 = np.array([248, 248, 246], np.float32) / 255.0
    c1 = np.array([229, 229, 226], np.float32) / 255.0
    t = np.clip(r / 0.78, 0, 1) ** 1.5
    return c0 * (1 - t[..., None]) + c1 * t[..., None]

def enhance(F, a):
    """Gentle tone polish on the product only: percentile levels + mild clarity."""
    m = a > 0.6
    if m.sum() < 500:
        return F
    lum = (F * np.array([0.299, 0.587, 0.114], np.float32)).sum(-1)
    lo, hi = np.percentile(lum[m], 0.6), np.percentile(lum[m], 99.6)
    lo = min(lo, 0.06); hi = max(hi, 0.80)
    G = np.clip((F - lo) / max(hi - lo, 0.3), 0, 1)
    G = F * 0.35 + G * 0.65
    # clarity: unsharp on luminance
    blur = cv2.GaussianBlur(G, (0, 0), 2.0)
    G = np.clip(G + 0.18 * (G - blur), 0, 1)
    return G

def place(F, a, size=2048, fill=0.82, use_sr=True, sr_min=2.0):
    h, w = a.shape
    sc = min(size * fill / w, size * fill / h)
    used_sr = False
    if use_sr and sc > sr_min:
        F = sr4(F); a = cv2.resize(a, (w * 4, h * 4), interpolation=cv2.INTER_CUBIC)
        h, w = a.shape; sc = sc / 4; used_sr = True
    nw, nh = max(1, int(round(w * sc))), max(1, int(round(h * sc)))
    interp = cv2.INTER_AREA if sc < 1 else cv2.INTER_LANCZOS4
    Fr = np.clip(cv2.resize(F, (nw, nh), interpolation=interp), 0, 1)
    ar = np.clip(cv2.resize(a, (nw, nh), interpolation=interp), 0, 1)
    if not used_sr and sc > 1:
        bl = cv2.GaussianBlur(Fr, (0, 0), 1.2); Fr = np.clip(Fr + 0.35 * (Fr - bl), 0, 1)
    bg = studio(size)
    ox = (size - nw) // 2
    oy = int((size - nh) * 0.47)
    A = np.zeros((size, size), np.float32); A[oy:oy + nh, ox:ox + nw] = ar
    drop = cv2.GaussianBlur(np.roll(A, int(size * 0.010), axis=0), (0, 0), size * 0.011) * 0.20
    cs = np.zeros_like(A)
    cv2.ellipse(cs, (ox + nw // 2, min(size - 1, oy + nh - int(size * 0.003))), (max(4, int(nw * 0.44)), max(3, int(size * 0.010))), 0, 0, 360, 1.0, -1)
    cs = cv2.GaussianBlur(cs, (0, 0), size * 0.013) * 0.26
    sh = np.clip(drop + cs, 0, 0.42)
    out = bg * (1 - sh[..., None])
    reg = out[oy:oy + nh, ox:ox + nw]
    reg[:] = Fr * ar[..., None] + reg * (1 - ar[..., None])
    return out, used_sr, sc

def render(png, dst, size=2048):
    im = np.array(Image.open(png).convert('RGBA')).astype(np.float32) / 255.0
    F, a = im[..., :3], im[..., 3]
    F = enhance(F, a)
    out, used_sr, sc = place(F, a, size=size)
    Image.fromarray((np.clip(out, 0, 1) * 255 + .5).astype(np.uint8)).save(dst, quality=90, subsampling=0, optimize=True, progressive=True)
    return used_sr

if __name__ == '__main__':
    os.makedirs('/home/claude/photos/out', exist_ok=True)
    for n in sys.argv[1:]:
        t = time.time()
        u = render(f'/home/claude/photos/cut/{n}.png', f'/home/claude/photos/out/{n}.jpg')
        print(n, 'sr' if u else 'lanczos', f'{time.time() - t:.1f}s', flush=True)
