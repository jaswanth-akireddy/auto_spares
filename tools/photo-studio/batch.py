import sys, os, json, time, glob, traceback
import numpy as np, cv2
from PIL import Image, ImageOps
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here)
import pipeline, compose, cut, logo, lib

OUT = os.environ.get('RL_OUT', '/home/claude/photos/out')
SRC = os.environ.get('RL_SRC', '/home/claude/photos/in/src')
os.makedirs(OUT, exist_ok=True)

def save(arr01_or_u8, dst):
    a = arr01_or_u8
    if a.dtype != np.uint8:
        a = (np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)
    Image.fromarray(a).save(dst, quality=90, subsampling=0, optimize=True, progressive=True)

def load_crop(n, roi):
    rgb = cut.load(glob.glob(f'{SRC}/{n[:4]}.*')[0])
    if roi:
        H, W = rgb.shape[:2]
        rgb = rgb[int(roi[1] * H):int(roi[3] * H), int(roi[0] * W):int(roi[2] * W)].copy()
    return rgb

def keep_photo(job):
    rgb = load_crop(job['n'], job.get('roi'))
    h, w = rgb.shape[:2]
    hull, pc = logo.placard_mask(rgb, min_area_frac=0.0015)
    mask = cv2.dilate(pc, np.ones((9, 9), np.uint8))
    if job.get('marks', False):
        mask = cv2.bitwise_or(mask, logo.logo_mark_mask(rgb))
    for (x0, y0, x1, y1) in job.get('boxes', []):
        mask[int(y0 * h):int(y1 * h), int(x0 * w):int(x1 * w)] = 255
    bgr = cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR)
    if mask.any():
        n_, lab, st, _ = cv2.connectedComponentsWithStats((mask > 0).astype(np.uint8), 8)
        # inpaint each region (crop based LaMa)
        for i in range(1, n_):
            mi = (lab == i).astype(np.uint8) * 255
            bgr = lib.inpaint(bgr, mi, max_side=int(os.environ.get('RL_LAMA', '1024')))
    rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB).astype(np.float32) / 255
    # gentle polish
    lum = (rgb * np.array([0.299, 0.587, 0.114], np.float32)).sum(-1)
    lo, hi = np.percentile(lum, 0.5), np.percentile(lum, 99.5)
    g = np.clip((rgb - lo) / max(hi - lo, 0.3), 0, 1)
    rgb = rgb * 0.45 + g * 0.55
    target = 2048
    sc = min(1.0 * target / max(h, w), 4.0)
    if sc > 1.3:
        up = compose.sr4(rgb)
        rgb = cv2.resize(up, (int(w * sc), int(h * sc)), interpolation=cv2.INTER_AREA)
    elif sc < 1:
        rgb = cv2.resize(rgb, (int(w * sc), int(h * sc)), interpolation=cv2.INTER_AREA)
    bl = cv2.GaussianBlur(rgb, (0, 0), 1.0); rgb = np.clip(rgb + 0.25 * (rgb - bl), 0, 1)
    return rgb

def tech(job):
    rgb = load_crop(job['n'], job.get('roi'))
    h, w = rgb.shape[:2]
    s = max(h, w)
    canvas = np.full((s, s, 3), 255, np.uint8)
    canvas[(s - h) // 2:(s - h) // 2 + h, (s - w) // 2:(s - w) // 2 + w] = rgb
    if s > 2048:
        canvas = cv2.resize(canvas, (2048, 2048), interpolation=cv2.INTER_AREA)
    return canvas

def run(jobs, log):
    t0 = time.time()
    for i, job in enumerate(jobs):
        dst = f"{OUT}/{job['id']}.jpg"
        if os.path.exists(dst):
            continue
        t = time.time()
        try:
            if job['kind'] == 'C':
                rgba, kind = pipeline.cutout(job['n'], roi=job.get('roi'), excl=job.get('excl'), force_backdrop=job.get('bd'), cache_id=job['id'], placard=job.get('placard', False), boxes=job.get('boxes'), wmpoly=job.get('wmpoly'), marks=job.get('marks', True), solid=job.get('solid', False))
                if rgba is None:
                    print(f"{job['id']} EMPTY", file=log, flush=True); continue
                F = rgba[..., :3].astype(np.float32) / 255; a = rgba[..., 3].astype(np.float32) / 255
                out, used, sc = compose.place(compose.enhance(F, a), a, size=2048, use_sr=True)
                save(out, dst)
                Image.fromarray(rgba, 'RGBA').save(f"{OUT}/{job['id']}.cut.png", compress_level=1)
                info = f"{kind} {'sr' if used else ''}"
            elif job['kind'] in ('R', 'K'):
                save(keep_photo(job), dst); info = 'keep'
            elif job['kind'] == 'T':
                save(tech(job), dst); info = 'tech'
            print(f"{i + 1}/{len(jobs)} {job['id']} {info} {time.time() - t:.1f}s total {time.time() - t0:.0f}s", file=log, flush=True)
        except Exception as ex:
            print(f"{job['id']} ERR {ex!r}"[:300], file=log, flush=True)
            traceback.print_exc(file=log)

if __name__ == '__main__':
    jobs = json.load(open(sys.argv[1]))
    run(jobs, sys.stdout)
