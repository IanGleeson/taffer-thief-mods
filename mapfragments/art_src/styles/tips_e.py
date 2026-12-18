"""Two-page split (2026-12-18): drawing helpers for the new street pages (first used by m5_streets.py).
lowest_floors: what a street plan shows (the lowest walkable floor at each spot: street, indoors or water);
hatch: quick diagonal shading clipped to a mask; lamp: a lamp-post mark; printed_rule: a printer's rule."""
import math, random
import cv2, numpy as np
import frag as G

W, H = G.W, G.H


def lowest_floors(M, P, polys, skip=None):
    """Masks (uint8 0/255) of the street plan inside panel P: street (outdoor floors that are the lowest
    non-water floor at their spot), indoor (the lowest floor is inside a building), water (water cells),
    bridge (a street floor standing over water). skip(p) -> True leaves a polygon out."""
    zb = np.full((H, W), 1e9, np.float32)
    kind = np.zeros((H, W), np.uint8)
    water = np.zeros((H, W), np.uint8)
    for p in sorted(polys, key=lambda p: -p['z']):
        if skip and skip(p): continue
        pts = [np.array([P.T(v) for v in p['verts']], np.int32)]
        if p['medium'] == 2:
            cv2.fillPoly(water, pts, 255); continue
        m = np.zeros((H, W), np.uint8); cv2.fillPoly(m, pts, 1)
        sel = m > 0
        zb[sel] = p['z']; kind[sel] = 1 if p['out'] else 2
    street = np.where(kind == 1, 255, 0).astype(np.uint8)
    indoor = np.where(kind == 2, 255, 0).astype(np.uint8)
    bridge = cv2.bitwise_and(street, water)
    return street, indoor, cv2.subtract(water, street), bridge


def hatch(canvas, mask, col, spacing=9, angle=45, width=1.6, alpha=110, seed=0, wobble=0.6):
    """Diagonal shading lines clipped to mask, drawn on a K.Canvas (2x)."""
    r = random.Random(seed)
    a = math.radians(angle)
    d, n = np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)])
    ys, xs = np.nonzero(mask)
    if not len(xs): return
    cx, cy = xs.mean(), ys.mean()
    R = math.hypot(xs.max() - xs.min(), ys.max() - ys.min())
    step = 3
    for k in np.arange(-R, R, spacing):
        base = np.array([cx, cy]) + n * k
        run = []
        for t in np.arange(-R, R, step):
            q = base + d * t
            x, y = int(q[0]), int(q[1])
            inside = 0 <= x < W and 0 <= y < H and mask[y, x] > 0
            if inside: run.append((q[0] + r.uniform(-wobble, wobble), q[1] + r.uniform(-wobble, wobble)))
            elif run:
                if len(run) > 2: canvas.d.line([(u * 2, v * 2) for u, v in run], fill=tuple(col) + (alpha,), width=int(width * 2))
                run = []
        if len(run) > 2: canvas.d.line([(u * 2, v * 2) for u, v in run], fill=tuple(col) + (alpha,), width=int(width * 2))


def lamp(canvas, c, col, r=6, width=2.0):
    """A lamp post as a quick pen mark: a small ring with a dot in it."""
    x, y = c
    canvas.d.ellipse([(x - r) * 2, (y - r) * 2, (x + r) * 2, (y + r) * 2], outline=tuple(col) + (255,), width=int(width * 2))
    canvas.d.ellipse([(x - 1.6) * 2, (y - 1.6) * 2, (x + 1.6) * 2, (y + 1.6) * 2], fill=tuple(col) + (255,))


def printed_rule(canvas, x0, x1, y, col, width=2.0, double=False):
    """A printer's rule across a form (straight, even)."""
    canvas.d.line([(x0 * 2, y * 2), (x1 * 2, y * 2)], fill=tuple(col) + (255,), width=int(width * 2))
    if double: canvas.d.line([(x0 * 2, (y + 5) * 2), (x1 * 2, (y + 5) * 2)], fill=tuple(col) + (255,), width=2)


def fill_holes(mask, min_area=0):
    """The mask with every enclosed hole filled (outer outlines only)."""
    cs, _ = cv2.findContours((mask > 0).astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    out = np.zeros_like(mask)
    cv2.drawContours(out, [c for c in cs if cv2.contourArea(c) >= min_area], -1, 255, -1)
    return out
