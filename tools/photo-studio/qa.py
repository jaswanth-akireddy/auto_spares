import sys, os, glob, json
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
OUT = '/home/claude/photos/out'
def residual_score(png):
    im = np.array(Image.open(png))
    rgb, a = im[..., :3], im[..., 3]
    hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV_FULL)
    H = hsv[..., 0].astype(np.float32) * 360 / 256; S = hsv[..., 1]; V = hsv[..., 2]
    col = ((S > 45) & (V > 50) & (((H >= 215) & (H <= 290)) | ((H >= 300) & (H <= 345)))) & (a > 128)
    light = cv2.dilate(((S < 50) & (V > 170)).astype(np.uint8), np.ones((9, 9), np.uint8)) > 0
    marks = (col & light).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(marks, 8)
    small = [i for i in range(1, n) if 4 <= st[i, cv2.CC_STAT_AREA] <= 0.002 * a.size]
    return len(small)
def sheet(ids, path, cell=300, cols=6):
    rows = (len(ids) + cols - 1) // cols
    s = Image.new('RGB', (cols * cell, rows * cell), (60, 60, 60)); d = ImageDraw.Draw(s)
    f = ImageFont.load_default()
    for i, n in enumerate(ids):
        im = Image.open(f'{OUT}/{n}.jpg'); im.thumbnail((cell - 6, cell - 6))
        x, y = (i % cols) * cell + 3, (i // cols) * cell + 3
        s.paste(im, (x, y)); d.text((x + 3, y + 3), n, fill=(255, 0, 0), font=f)
    s.save(path, quality=82)
if __name__ == '__main__':
    ids = sys.argv[1:]
    sheet(ids, '/tmp/qa.jpg')
