import os
import numpy as np, cv2, torch, onnxruntime as ort, time
torch.set_num_threads(int(os.environ.get('RL_THREADS', '2')))
_lama = None
def lama():
    global _lama
    if _lama is None:
        _lama = torch.jit.load(os.environ.get('RL_MODELS', '/home/claude/models') + '/big-lama.pt', map_location='cpu').eval()
    return _lama

def inpaint(img_bgr, mask, max_side=1024):
    """img_bgr uint8 HxWx3, mask uint8 HxW (255 = fill). Runs LaMa on a crop around the mask at <=max_side, pastes back."""
    H, W = mask.shape
    ys, xs = np.where(mask > 0)
    if len(ys) == 0:
        return img_bgr.copy()
    y0, y1, x0, x1 = ys.min(), ys.max(), xs.min(), xs.max()
    bh, bw = y1 - y0 + 1, x1 - x0 + 1
    pad = int(max(bh, bw) * 0.8) + 32
    cy0, cy1 = max(0, y0 - pad), min(H, y1 + pad + 1)
    cx0, cx1 = max(0, x0 - pad), min(W, x1 + pad + 1)
    crop = img_bgr[cy0:cy1, cx0:cx1]
    m = mask[cy0:cy1, cx0:cx1]
    ch, cw = m.shape
    s = min(1.0, max_side / max(ch, cw))
    if s < 1.0:
        crop_s = cv2.resize(crop, (int(cw * s), int(ch * s)), interpolation=cv2.INTER_AREA)
        m_s = cv2.resize(m, (int(cw * s), int(ch * s)), interpolation=cv2.INTER_NEAREST)
    else:
        crop_s, m_s = crop, m
    h, w = m_s.shape
    ph, pw = (8 - h % 8) % 8, (8 - w % 8) % 8
    rgb = cv2.cvtColor(crop_s, cv2.COLOR_BGR2RGB)
    rgb = np.pad(rgb, ((0, ph), (0, pw), (0, 0)), mode='reflect')
    mm = np.pad(m_s, ((0, ph), (0, pw)), mode='constant')
    t = torch.from_numpy(rgb).float().permute(2, 0, 1)[None] / 255.0
    tm = (torch.from_numpy(mm).float()[None, None] > 127).float()
    with torch.no_grad():
        out = lama()(t, tm)
    out = (out[0].permute(1, 2, 0).numpy() * 255).clip(0, 255).astype(np.uint8)[:h, :w]
    out = cv2.cvtColor(out, cv2.COLOR_RGB2BGR)
    if s < 1.0:
        out = cv2.resize(out, (cw, ch), interpolation=cv2.INTER_CUBIC)
    res = img_bgr.copy()
    region = res[cy0:cy1, cx0:cx1]
    # feathered blend only inside mask (dilated slightly)
    mk = cv2.dilate(m, np.ones((5, 5), np.uint8))
    mk = cv2.GaussianBlur(mk, (0, 0), 2).astype(np.float32)[..., None] / 255.0
    region[:] = (out * mk + region * (1 - mk)).astype(np.uint8)
    return res

_bref = None
def birefnet():
    global _bref
    if _bref is None:
        so = ort.SessionOptions(); so.intra_op_num_threads = 2; so.enable_cpu_mem_arena = False
        _bref = ort.InferenceSession('/home/claude/models/BiRefNet-general-bb_swin_v1_tiny-epoch_232.onnx', so, providers=['CPUExecutionProvider'])
    return _bref

def matte(img_bgr):
    """Returns float alpha HxW in [0,1] using BiRefNet at 1024."""
    H, W = img_bgr.shape[:2]
    x = cv2.resize(cv2.cvtColor(img_bgr, cv2.COLOR_BGR2RGB), (1024, 1024), interpolation=cv2.INTER_AREA).astype(np.float32) / 255.0
    x = (x - np.array([0.485, 0.456, 0.406], np.float32)) / np.array([0.229, 0.224, 0.225], np.float32)
    x = x.transpose(2, 0, 1)[None]
    sess = birefnet()
    out = sess.run(None, {sess.get_inputs()[0].name: x})[0]
    a = out[0, 0] if out.ndim == 4 else out[0]
    a = 1 / (1 + np.exp(-a)) if (a.min() < 0 or a.max() > 1) else a
    return cv2.resize(a.astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC).clip(0, 1)
