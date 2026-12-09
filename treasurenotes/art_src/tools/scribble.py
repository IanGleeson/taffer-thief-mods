"""Turn a line drawing into a hasty scribble: the longest outlines only, simplified hard, redrawn as
wobbly single pen strokes (some overshooting, some broken).  python scribble.py id [id ...]
reads pics/prev/<id>.png or pics/final/<id>.png (a restyled drawing), writes pics/final/<id>.png"""
import os, sys, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np, cv2
from PIL import Image
import noteart as NA
K = NA.K


def scribble(src, out, keep=34, eps=0, seed=1):
    im = Image.open(src).convert('L')
    W = 1200; H = int(W * im.height / im.width)
    small = np.asarray(im.resize((300, int(300 * im.height / im.width)), Image.LANCZOS))
    small = cv2.medianBlur(cv2.GaussianBlur(small, (0, 0), 1.6), 5)          # kill bricks, keep structure
    e = cv2.Canny(small, 40, 110)
    segs = cv2.HoughLinesP(e, 1, np.pi / 180, 18, minLineLength=22, maxLineGap=6)
    segs = [] if segs is None else [tuple(float(v) for v in l) for l in segs.reshape(-1, 4)]
    segs.sort(key=lambda l: -np.hypot(l[2] - l[0], l[3] - l[1]))
    picked = []
    for l in segs:                                   # skip near-duplicates of longer lines
        mx, my = (l[0] + l[2]) / 2, (l[1] + l[3]) / 2
        ang = np.arctan2(l[3] - l[1], l[2] - l[0]) % np.pi
        dup = False
        for m in picked:
            a2 = np.arctan2(m[3] - m[1], m[2] - m[0]) % np.pi
            d = abs(ang - a2); d = min(d, np.pi - d)
            # distance from midpoint to the other line
            vx, vy = m[2] - m[0], m[3] - m[1]; L = np.hypot(vx, vy) + 1e-6
            dist = abs((mx - m[0]) * vy - (my - m[1]) * vx) / L
            if d < 0.12 and dist < 6: dup = True; break
        if not dup: picked.append(l)
        if len(picked) >= keep: break
    f = W / 300.0
    rnd = random.Random(seed)
    cv = K.Canvas(W, H)
    for i, (x0, y0, x1, y1) in enumerate(picked):
        x0, y0, x1, y1 = x0 * f, y0 * f, x1 * f, y1 * f
        ov = rnd.uniform(-0.04, 0.12)                # hasty: under- or overshoot the corners
        dx, dy = x1 - x0, y1 - y0
        p0 = (x0 - dx * ov * rnd.random(), y0 - dy * ov * rnd.random()); p1 = (x1 + dx * ov, y1 + dy * ov)
        mid = ((p0[0] + p1[0]) / 2 + rnd.uniform(-4, 4), (p0[1] + p1[1]) / 2 + rnd.uniform(-4, 4))
        cv.stroke([p0, mid, p1], rnd.uniform(3.2, 5.2), (25, 18, 12), amp=1.8, seed=seed + i * 3, closed=False)
        if rnd.random() < 0.25:                      # the odd doubled stroke
            cv.stroke([(p0[0] + 3, p0[1] + 2), (p1[0] + 2, p1[1] + 3)], 2.4, (25, 18, 12), amp=2.4, seed=seed + i * 5, closed=False)
    lay = cv.layer.resize((W, H), Image.LANCZOS)
    img = Image.alpha_composite(Image.new('RGBA', (W, H), (255, 255, 255, 255)), lay).convert('RGB')
    img.save(out)


if __name__ == '__main__':
    for i in sys.argv[1:]:
        src = os.path.join(HERE, 'pics', 'prev', i + '.png')
        if not os.path.exists(src): src = os.path.join(HERE, 'pics', 'final', i + '.png')
        os.makedirs(os.path.join(HERE, 'pics', 'scrib'), exist_ok=True)
        scribble(src, os.path.join(HERE, 'pics', 'scrib', i + '.png'), seed=len(i) * 7 + ord(i[-1]))
        print('scribbled', i)
