import numpy as np, cv2, torch
import lib
def lama_full(rgb, mask, max_side=1280):
    """LaMa over the whole frame (for scattered masks). rgb uint8 RGB, mask uint8. Returns uint8 RGB."""
    H, W = mask.shape
    if not mask.any():
        return rgb
    s = min(1.0, max_side / max(H, W))
    w, h = int(round(W * s)) // 8 * 8, int(round(H * s)) // 8 * 8
    x = cv2.resize(rgb, (w, h), interpolation=cv2.INTER_AREA)
    m = cv2.resize(mask, (w, h), interpolation=cv2.INTER_NEAREST)
    m = cv2.dilate(m, np.ones((3, 3), np.uint8))
    t = torch.from_numpy(x).float().permute(2, 0, 1)[None] / 255.0
    tm = (torch.from_numpy(m).float()[None, None] > 127).float()
    with torch.no_grad():
        out = lib.lama()(t, tm)
    out = (out[0].permute(1, 2, 0).numpy() * 255).clip(0, 255).astype(np.uint8)
    out = cv2.resize(out, (W, H), interpolation=cv2.INTER_CUBIC)
    mk = cv2.GaussianBlur(cv2.dilate(mask, np.ones((3, 3), np.uint8)).astype(np.float32) / 255.0, (0, 0), 1.2)[..., None]
    return (out * mk + rgb * (1 - mk)).astype(np.uint8)
