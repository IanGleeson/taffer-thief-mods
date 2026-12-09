"""Turn a game screenshot into a sepia pen-and-ink sketch on white (for multiplying onto parchment).
  XDoG edges (contours) + tonal hatching (three directions by darkness) + a ragged vignette.
python inkfilter.py in.png out.png [gamma] [edge]"""
import sys
import numpy as np, cv2
from PIL import Image

INK = np.array([52, 30, 14], np.float32) / 255


def xdog(g, sigma=1.1, k=1.6, p=22.0, eps=0.62, phi=12.0):
    a = cv2.GaussianBlur(g, (0, 0), sigma); b = cv2.GaussianBlur(g, (0, 0), sigma * k)
    d = (1 + p) * a - p * b
    return np.where(d >= eps, 1.0, 1.0 + np.tanh(phi * (d - eps)))


def hatch(shape, spacing, angle, width=1.2, wobble=1.5, seed=0):
    h, w = shape
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    rng = np.random.default_rng(seed)
    t = np.deg2rad(angle)
    u = xx * np.cos(t) + yy * np.sin(t)
    n = cv2.GaussianBlur(rng.standard_normal((h // 16 + 1, w // 16 + 1)).astype(np.float32), (0, 0), 1.5)
    u = u + cv2.resize(n, (w, h)) * wobble * 4
    d = np.abs((u % spacing) - spacing / 2)
    return np.clip(1 - (d - width / 2), 0, 1)       # 1 on a line


def ink(img, gamma=1.0, edge=1.0, seed=3, vignette=True, levels=(0.42, 0.28, 0.15)):
    a = np.asarray(img.convert('RGB')).astype(np.float32) / 255
    g = cv2.cvtColor(a, cv2.COLOR_RGB2GRAY)
    # even out the game's lighting so dark rooms still read
    cl = cv2.createCLAHE(clipLimit=2.5, tileGridSize=(8, 8)).apply((g * 255).astype(np.uint8)).astype(np.float32) / 255
    g = np.clip(cl ** gamma, 0, 1)
    gs = cv2.bilateralFilter(g, 9, 0.12, 6)
    h, w = g.shape
    a1 = cv2.GaussianBlur(gs, (0, 0), 1.0); b1 = cv2.GaussianBlur(gs, (0, 0), 2.2)
    dog = (b1 - a1) / (cv2.GaussianBlur(gs, (0, 0), 12) + 0.08)   # relative: dim rooms keep their lines
    e = np.clip((dog - 0.04) / 0.10, 0, 1)                         # 1 = ink (the dark side of an edge)
    e = np.clip(e * edge, 0, 1) * 0.9
    tone = cv2.GaussianBlur(gs, (0, 0), 2.0)
    lo, hi = np.percentile(tone, 3), np.percentile(tone, 97)
    tone = np.clip((tone - lo) / max(hi - lo, 1e-3), 0, 1)
    hat = np.zeros_like(g)
    sp = max(7, w // 120)
    for lv, ang, s in zip(levels, (35, -55, 80), (sp, sp, sp + 1)):
        m = np.clip((lv - tone) / 0.08, 0, 1)           # darker than lv -> this layer of strokes
        hat = np.maximum(hat, hatch(g.shape, s, ang, 0.9, 1.5, seed + int(lv * 100)) * m * 0.7)
    inkm = np.maximum(e, hat)
    inkm = cv2.GaussianBlur(inkm, (0, 0), 0.6)
    if vignette:      # ragged fade to bare paper at the edges, like a sketch that stops
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        r = np.sqrt(((xx - w / 2) / (w * 0.48)) ** 2 + ((yy - h / 2) / (h * 0.48)) ** 2)
        rng = np.random.default_rng(seed)
        n = cv2.resize(cv2.GaussianBlur(rng.standard_normal((24, 24)).astype(np.float32), (0, 0), 2), (w, h))
        fade = np.clip((1.0 - r + n * 0.25) / 0.18, 0, 1)
        inkm *= fade
    out = 1 - inkm[..., None] * (1 - INK)
    return Image.fromarray((out * 255).astype(np.uint8), 'RGB')


if __name__ == '__main__':
    a = sys.argv[1:]
    im = Image.open(a[0])
    ink(im, float(a[2]) if len(a) > 2 else 1.0, float(a[3]) if len(a) > 3 else 1.0).save(a[1])
    print('ok')
