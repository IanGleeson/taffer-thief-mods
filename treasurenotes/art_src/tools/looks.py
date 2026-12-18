"""Each note's own sheet (2026-12-16): the paper its writer would have to hand, cut or torn to its own
shape, and the wear its story calls for. The paper textures come from the map pages' kit
(mapfragments/art_src/styles/kit.py, made at map-page size and scaled to the note); the outline and the
wear are made here at note size (1280x960). A note's 'look' in design.py:
    look = dict(paper='wrapping', shape='scrap', seed=3, rot=-2.5, tone=(1, 1, 1),
                wear=[('fold', 'v'), ('ring', (980, 700), 90), ...])
paper:  any kit paper: wrapping ledger thin drillbook vellum laid cheap parchment smeared survey sugar
        bookpage linen papyrus journal_damp glyphback, or 'plain' (a clean cream sheet).
shape:  torn (all four sides torn), scrap (a smaller piece torn off something, turned a little), cut
        (a trimmed sheet), card (stiff, rounded corners), half (cut on three sides, torn along one).
"""
import os, sys, math
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter

import os as _os; MODS = _os.path.normpath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '../../..')).replace('\\', '/') + '/'  # this checkout's mods-src
STY = MODS + r'mapfragments/art_src/styles'
if STY not in sys.path: sys.path.insert(0, STY)
import kit as S

BW, BH = 1280, 960


def _noise(h, w, scale, seed):
    rng = np.random.default_rng(seed)
    s = rng.random((h // scale + 2, w // scale + 2)).astype(np.float32)
    return cv2.resize(s, (w, h), interpolation=cv2.INTER_CUBIC)[:h, :w]


# ---- paper -----------------------------------------------------------------------------------------
def texture(name, seed, tone=(1, 1, 1), args=None):
    """The paper's surface at note size (float RGB 0..1), from the map kit, its black frame cropped off."""
    if name == 'plain':
        t = np.ones((BH, BW, 3), np.float32) * (np.array([234, 224, 198], np.float32) / 255)
        t *= (0.95 + 0.07 * _noise(BH, BW, 260, seed))[..., None]
        t += (np.random.default_rng(seed).random((BH, BW, 1)).astype(np.float32) - 0.5) * 0.025
    else:
        img = getattr(S, name)(seed=seed, **(args or {}))
        if isinstance(img, Image.Image): img = np.asarray(img.convert('RGB')).astype(np.float32) / 255
        H, W = img.shape[:2]
        img = img[int(H * 0.09):int(H * 0.91), int(W * 0.07):int(W * 0.93)]      # inside the torn edge
        t = cv2.resize(img.astype(np.float32), (BW, BH), interpolation=cv2.INTER_AREA)
    return np.clip(t * np.array(tone, np.float32), 0, 1)


def _ragged(poly, seed, lo, hi):
    """Walk a closed outline and push it in and out: slow wander (lo px) plus fine tearing (hi px)."""
    rng = np.random.default_rng(seed)
    out = []
    n = len(poly)
    for i in range(n):
        a, b = np.array(poly[i], float), np.array(poly[(i + 1) % n], float)
        L = np.linalg.norm(b - a); k = max(2, int(L / 5))
        nrm = np.array([-(b - a)[1], (b - a)[0]]) / max(L, 1e-6)
        m = max(3, k // 30)
        slow = np.interp(np.linspace(0, m, k), np.arange(m + 1), rng.normal(0, 1, m + 1)) * lo
        fine = rng.normal(0, 1, k) * hi * 0.4 + np.interp(np.linspace(0, k // 5, k), np.arange(k // 5 + 1), rng.normal(0, 1, k // 5 + 1)) * hi
        for j in range(k):
            t = j / k
            out.append(tuple(a + (b - a) * t + nrm * (slow[j] + fine[j]) * (math.sin(math.pi * t) ** 0.25)))
    return out


def outline(shape, seed, rot=0.0):
    """The sheet's shape as a soft mask (BH, BW): 1 = paper."""
    rng = np.random.default_rng(seed)
    if shape == 'scrap':
        mx, my = rng.uniform(70, 110), rng.uniform(60, 95)
        box = [(mx, my), (BW - mx * rng.uniform(0.8, 1.3), my * rng.uniform(0.7, 1.4)),
               (BW - mx * rng.uniform(0.8, 1.2), BH - my * rng.uniform(0.8, 1.3)), (mx * rng.uniform(0.8, 1.4), BH - my)]
        poly = _ragged(box, seed, 16, 7)
    elif shape == 'torn':
        poly = _ragged([(48, 44), (BW - 48, 44), (BW - 48, BH - 44), (48, BH - 44)], seed, 12, 5)
    elif shape == 'half':
        m = 52
        poly = [(m, m), (BW - m, m)] + _ragged([(BW - m, m), (BW - m, BH - m)], seed, 14, 7)[:-1] + [(BW - m, BH - m), (m, BH - m)]
    elif shape == 'card':
        m, r = 60, 26
        im = np.zeros((BH, BW), np.uint8)
        cv2.rectangle(im, (m + r, m), (BW - m - r, BH - m), 255, -1); cv2.rectangle(im, (m, m + r), (BW - m, BH - m - r), 255, -1)
        for cx, cy in ((m + r, m + r), (BW - m - r, m + r), (m + r, BH - m - r), (BW - m - r, BH - m - r)):
            cv2.circle(im, (cx, cy), r, 255, -1, cv2.LINE_AA)
        poly = None; mask = im
    else:                                                       # cut: trimmed, the edges a little worn
        m = 50
        poly = _ragged([(m, m), (BW - m, m), (BW - m, BH - m), (m, BH - m)], seed, 1.5, 1.2)
    if poly is not None:
        mask = np.zeros((BH, BW), np.uint8)
        cv2.fillPoly(mask, [np.array(poly, np.int32)], 255, cv2.LINE_AA)
    if rot:
        M = cv2.getRotationMatrix2D((BW / 2, BH / 2), rot, 1.0)
        mask = cv2.warpAffine(mask, M, (BW, BH))
    return cv2.GaussianBlur(mask, (0, 0), 1.0).astype(np.float32) / 255


def sheet(look, nid):
    """Paper + outline on the book frame's black -> RGBA 1280x960 (opaque)."""
    seed = look.get('seed', abs(hash(nid)) % 1000)
    t = texture(look.get('paper', 'plain'), seed, look.get('tone', (1, 1, 1)), look.get('paper_args'))
    m = outline(look.get('shape', 'cut'), seed, look.get('rot', 0.0))
    d = cv2.distanceTransform((m > 0.5).astype(np.uint8), cv2.DIST_L2, 5)
    t = t * (1 - np.clip(1 - d / look.get('edge_px', 26), 0, 1)[..., None] ** 2 * look.get('edge_dark', 0.28))
    bg = np.array([10, 9, 8], np.float32) / 255
    out = t * m[..., None] + bg * (1 - m[..., None])
    a = np.zeros((BH, BW, 4), np.uint8); a[..., :3] = np.clip(out * 255, 0, 255).astype(np.uint8); a[..., 3] = 255
    return Image.fromarray(a, 'RGBA'), m


# ---- wear (after the writing: stains darken the ink too) -------------------------------------------
def wear(img, ops, paper_mask, seed=0):
    f = np.asarray(img.convert('RGB')).astype(np.float32) / 255
    yy, xx = np.mgrid[0:BH, 0:BW].astype(np.float32)
    rng = np.random.default_rng(seed)
    pm = paper_mask[..., None]

    def lay_on(a, col):                       # multiply a stain of colour col (0..255) at strength a
        nonlocal f
        f = f * (1 - (a[..., None] * pm) * (1 - np.array(col, np.float32) / 255))

    for op in ops:
        k = op[0]
        if k == 'fold':                       # folded to carry: a soft shadow and a light ridge per crease
            dirs = {'v': ['v'], 'h': ['h'], 'both': ['v', 'h'], 'three': ['h3']}[op[1]]
            for d in dirs:
                pos = [BW / 2 + rng.uniform(-30, 30)] if d == 'v' else [BH / 2 + rng.uniform(-20, 20)] if d == 'h' else [BH / 3, BH * 2 / 3]
                for p in pos:
                    q = (xx if d == 'v' else yy) - p - (np.sin((yy if d == 'v' else xx) / 140) * 3)
                    f *= (1 - 0.10 * np.exp(-(q / 5) ** 2) + 0.05 * np.exp(-((q + 7) / 4) ** 2))[..., None] ** pm
                    f *= (1 - 0.05 * np.exp(-(q / 18) ** 2) * (_noise(BH, BW, 30, seed + int(p)) > 0.5))[..., None] ** pm
        elif k == 'ring':                     # a wet cup set down on it
            (cx, cy), r = op[1], op[2]
            ang = np.arctan2(yy - cy, xx - cx)
            dd = np.hypot(xx - cx, yy - cy) - r * (1 + 0.03 * np.sin(ang * 3 + seed))
            rim = np.exp(-(dd / 3.0) ** 2) * (0.6 + 0.5 * _noise(BH, BW, 18, seed + 1))
            if len(op) > 3: rim *= ((ang < op[3][0]) | (ang > op[3][1]))
            inside = np.clip(-dd / 22, 0, 1) * 0.10
            lay_on(np.clip(rim * 0.55 + inside, 0, 1), (130, 88, 48))
        elif k == 'water':                    # got wet and dried: a pale wash with a brown tide line, ink run
            (cx, cy), r = op[1], op[2]
            fld = 1 - np.hypot(xx - cx, (yy - cy) * 1.2) / r + (_noise(BH, BW, max(20, int(r / 4)), seed + 2) - 0.5) * 0.7
            inside = np.clip(fld / 0.06, 0, 1)
            tide = np.exp(-(fld / 0.03) ** 2) * (fld > -0.05)
            blur = cv2.GaussianBlur(f, (0, 0), 2.2)
            f = f * (1 - inside[..., None] * 0.6) + blur * inside[..., None] * 0.6               # the ink ran
            f = f + (1 - f) * (inside * 0.10)[..., None] * pm                                     # washed paler
            lay_on(np.clip(tide * 0.5 + inside * 0.06, 0, 1), (150, 110, 60))
        elif k == 'grime':                    # handled for weeks: dirt at the edges and fingermarks
            d = cv2.distanceTransform((paper_mask > 0.5).astype(np.uint8), cv2.DIST_L2, 5)
            g = np.clip(1 - d / op[1][1], 0, 1) ** 1.5 * (0.6 + 0.5 * _noise(BH, BW, 40, seed + 3)) * op[1][0]
            lay_on(np.clip(g, 0, 1), (96, 84, 66))
        elif k == 'thumb':                    # a dirty thumbprint
            (tx, ty), col = op[1], (op[2] if len(op) > 2 else (80, 70, 60))
            an = rng.uniform(0, 3.14)
            u = (xx - tx) * math.cos(an) + (yy - ty) * math.sin(an); v = -(xx - tx) * math.sin(an) + (yy - ty) * math.cos(an)
            r = np.hypot(u / 24, v / 32)
            ridges = 0.5 + 0.5 * np.sin((v + u ** 2 / 50) * 0.9 + (_noise(BH, BW, 7, seed + 4) - 0.5) * 3)
            a = np.clip((1.05 - r) / 0.2, 0, 1) * (0.3 + 0.7 * ridges) * (0.4 + 0.6 * _noise(BH, BW, 5, seed + 5)) * 0.45
            lay_on(cv2.GaussianBlur(a.astype(np.float32), (0, 0), 0.8), col)
        elif k == 'burn':                     # scorched along one edge ('l','r','t','b'): char, brown, holes
            side = op[1]; depth = op[2] if len(op) > 2 else 80
            d = {'l': xx, 'r': BW - xx, 't': yy, 'b': BH - yy}[side]
            jag = (_noise(BH, BW, 60, seed + 6) - 0.5) * 70 + (_noise(BH, BW, 12, seed + 7) - 0.5) * 22
            t = d - depth + jag
            scorch = np.clip(1 - t / 70, 0, 1) ** 1.4
            lay_on(scorch * 0.8, (96, 56, 26))
            rim = np.exp(-(t / 7) ** 2)
            lay_on(rim * 0.9, (28, 16, 8))
            hole = (t < 0).astype(np.float32)
            f = f * (1 - hole[..., None]) + np.array([10, 9, 8], np.float32) / 255 * hole[..., None]
            paper_mask = paper_mask * (1 - hole); pm = paper_mask[..., None]
        elif k == 'blood':                    # a few dried drops and a smear
            (cx, cy) = op[1]
            th = np.zeros((BH, BW), np.float32)
            for j in range(op[2] if len(op) > 2 else 9):
                x, y, rr = cx + rng.normal(0, 60), cy + rng.normal(0, 45), rng.uniform(3, 11)
                th = np.maximum(th, np.clip((1 - np.hypot(xx - x, yy - y) / rr) / 0.15, 0, 1))
                for _ in range(int(rr / 3)):
                    sx, sy = x + rng.normal(0, rr * 2), y + rng.normal(0, rr * 2)
                    th = np.maximum(th, (np.hypot(xx - sx, yy - sy) < rng.uniform(1, 2.2)) * 0.9)
            m = (th > 0.05).astype(np.uint8)
            rim = cv2.GaussianBlur((m - cv2.erode(m, np.ones((3, 3), np.uint8))).astype(np.float32), (0, 0), 0.7)
            a = np.clip(0.3 + th * 0.7, 0, 1) * m + rim * 0.3
            f = f * (1 - (a[..., None] * pm) * (1 - np.array([0.42, 0.11, 0.07], np.float32)))
        elif k == 'crumple':                  # screwed up and smoothed out: flat facets, each lit a little differently,
            # with sharp creases where they meet
            n_pts = int(60 + 120 * op[1])
            px, py = rng.uniform(-80, BW + 80, n_pts), rng.uniform(-80, BH + 80, n_pts)
            sm = 4                                            # work small, then scale up: facets are large
            ys_, xs_ = np.mgrid[0:BH // sm, 0:BW // sm].astype(np.float32) * sm
            d = np.stack([(xs_ - x_) ** 2 + (ys_ - y_) ** 2 for x_, y_ in zip(px, py)], 0)
            idx = d.argmin(0)
            srt = np.sort(d, 0); edge = np.sqrt(srt[1]) - np.sqrt(srt[0])                 # distance to the nearest crease
            tilt = rng.normal(0, 0.035 * op[1], (n_pts, 2))
            gx_, gy_ = tilt[idx, 0], tilt[idx, 1]
            shade = 1 + (gx_ * ((xs_ - px[idx]) / 200) + gy_ * ((ys_ - py[idx]) / 200)) + rng.normal(0, 0.02 * op[1], n_pts)[idx]
            crease = np.exp(-(edge / 2.5) ** 2) * 0.10 * op[1]
            shade = cv2.resize((shade - crease).astype(np.float32), (BW, BH), interpolation=cv2.INTER_LINEAR)
            shade = cv2.GaussianBlur(shade, (0, 0), 0.8)
            f = f * np.clip(shade, 0.8, 1.08)[..., None] ** pm
        elif k == 'dirt':                     # soil or soot rubbed into a patch: a soft smudge, darker where pressed
            (cx, cy), r = op[1], op[2]
            N = S.K.noise
            fld = 1 - np.hypot(xx - cx, (yy - cy) * 1.3) / r + (N(BH, BW, 220, seed + 10) - 0.5) * 0.7
            a = np.clip(fld / 0.5, 0, 1) ** 1.2 * (0.35 + 0.8 * N(BH, BW, 90, seed + 11))
            grain = cv2.GaussianBlur(rng.random((BH, BW)).astype(np.float32), (0, 0), 1.2)
            a = a * (0.8 + 0.4 * grain) * (op[3] if len(op) > 3 else 0.35)
            lay_on(np.clip(a, 0, 1), (88, 74, 56))
    out = np.zeros((BH, BW, 4), np.uint8); out[..., :3] = np.clip(f * 255, 0, 255).astype(np.uint8); out[..., 3] = 255
    return Image.fromarray(out, 'RGBA')
