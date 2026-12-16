"""Worker D's helpers (third pass, 2026-12-16): pictures as things on the page and the wear they have had.

  card(pen, art, center, ...)   a picture on its own bit of paper (print, field-book slip, scrap), turned a
                                little, with a shadow, laid onto the pen's writing layer; wear on the paper
                                (fade, foxing, a ring, a crease, a torn-off corner, scorched edge, thumb
                                smudge) and how it is held (pin, tape, photo corners, glue).
  ring(pen, c, r)               a cup ring straight on the page (can run across a picture and the plan).
  fold(img, a, b)               a crease across the finished page (light ridge, dark valley).
  bearing(e)                    a shot's facing as a compass bearing (page up = north on these plans).
Everything here works in page px; the writing layer is supersampled (pen.n.ss)."""
import sys, os, math, random
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import kit as S, inkmap as K, shotart as SA

W, H = S.W, S.H


def _noise(h, w, scale, seed):
    return SA._noise(h, w, max(2, int(scale)), seed)


def _ragged(w, h, seed, amp=6.0, step=10, sides='lrtb'):
    """Outline of a w x h piece with torn sides (those in sides), the others cut straight."""
    r = np.random.default_rng(seed)
    pts = []
    def run(a, b, side):
        L = math.hypot(b[0] - a[0], b[1] - a[1]); n = max(2, int(L / step))
        k = max(3, n // 6)
        slow = np.interp(np.linspace(0, k, n), np.arange(k + 1), r.normal(0, 1, k + 1)) * amp
        fine = r.normal(0, 1, n) * amp * 0.35
        nx, ny = (b[1] - a[1]) / L, -(b[0] - a[0]) / L        # inward normal (clockwise outline)
        for j in range(n):
            t = j / n
            o = (abs(slow[j]) + abs(fine[j])) if side in sides else 0.0
            pts.append((a[0] + (b[0] - a[0]) * t - nx * o, a[1] + (b[1] - a[1]) * t - ny * o))
    run((0, 0), (w, 0), 't'); run((w, 0), (w, h), 'r'); run((w, h), (0, h), 'b'); run((0, h), (0, 0), 'l')
    return pts


def card(pen, art, center, angle=0.0, pad=(18, 18, 18, 18), paper=(236, 230, 212), grain=0.035, seed=0,
         outline='cut', torn_sides='lrtb', ruled=None, plate=None, caption=None, wear=(), hold=(), shadow=0.35,
         lay=None, ink=(40, 34, 28)):
    """Lay a picture on its own piece of paper onto the writing layer.
    art: RGBA (page px). pad: (left, top, right, bottom) paper round it, page px.
    outline: 'cut' (straight), 'torn' (torn_sides ragged), 'scrap' (all ragged and uneven).
    ruled: (spacing, colour, margin colour or None) - a field-book leaf's lines, under the picture.
    plate: colour of a printer's plate mark round the picture.
    caption: (text, font, size, colour, dy) printed/written on the paper under the picture (dy from art bottom).
    wear: ('fade', side 'l'|'r'|'t'|'b', amount) ('fox', n) ('ring', (fx, fy), r_px) ('crease', (fx0, fy0), (fx1, fy1))
          ('corner', 'tl'|'tr'|'bl'|'br', size_px) ('scorch', sides, depth_px) ('thumb', (fx, fy)) ('damp', (fx, fy), r_px)
          positions as parts of the card (0..1).
    hold: 'pin', 'pin2' (two pins), 'tape', 'tape1', 'corners', 'glue', 'nail'.
    Returns the card's page-px bounding box (x0, y0, x1, y1)."""
    ss = pen.n.ss
    aw, ah = art.size
    pl, pt, pr, pb = pad
    cw, ch = aw + pl + pr, ah + pt + pb
    CW, CH = cw * ss, ch * ss
    rng = np.random.default_rng(seed)
    # ---- the paper
    base = np.ones((CH, CW, 3), np.float32) * np.array(paper, np.float32) / 255
    base *= (1 - grain + 2 * grain * _noise(CH, CW, CW / 5, seed + 1))[..., None]
    base += (rng.random((CH, CW, 1)).astype(np.float32) - 0.5) * grain * 0.6
    if outline == 'cut':
        poly = _ragged(CW, CH, seed, amp=0.6 * ss, step=40 * ss, sides='lrtb')
    elif outline == 'torn':
        poly = _ragged(CW, CH, seed, amp=5 * ss, step=7 * ss, sides=torn_sides)
    else:
        poly = _ragged(CW, CH, seed, amp=11 * ss, step=8 * ss, sides='lrtb')
    alpha = np.zeros((CH, CW), np.uint8)
    cv2.fillPoly(alpha, [np.array(poly, np.int32)], 255)
    alpha = cv2.GaussianBlur(alpha, (0, 0), 0.8 * ss)
    img = Image.fromarray(np.concatenate([(np.clip(base, 0, 1) * 255).astype(np.uint8), alpha[..., None]], 2), 'RGBA')
    d = ImageDraw.Draw(img)
    if ruled:
        sp, rc, mc = ruled
        for y in np.arange(pt * ss * 0.6, CH - 6 * ss, sp * ss):
            d.line([(4 * ss, y), (CW - 4 * ss, y)], fill=tuple(rc) + (90,), width=max(1, ss))
        if mc: d.line([(pl * 0.55 * ss, 0), (pl * 0.55 * ss, CH)], fill=tuple(mc) + (110,), width=max(1, ss))
    if plate:                                   # the plate mark: the paper pressed round the picture
        m = 7 * ss
        d.rectangle([pl * ss - m, pt * ss - m, (pl + aw) * ss + m, (pt + ah) * ss + m], outline=tuple(plate) + (110,), width=max(2, ss))
        d.line([(pl * ss - m + ss, (pt + ah) * ss + m + ss), ((pl + aw) * ss + m + ss, (pt + ah) * ss + m + ss)], fill=(255, 255, 255, 120), width=ss)
    img.alpha_composite(art.resize((aw * ss, ah * ss), Image.LANCZOS), (pl * ss, pt * ss))
    if caption:
        txt, font, size, col, dy = caption
        ft = ImageFont.truetype(K.FONT[font], int(size * K.TEXT_SCALE * ss))
        d = ImageDraw.Draw(img)
        d.text((CW / 2, (pt + ah + dy) * ss), txt, font=ft, fill=tuple(col) + (255,), anchor='mm')
    a = np.asarray(img).astype(np.float32)
    rgb, al = a[..., :3] / 255, a[..., 3] / 255
    yy, xx = np.mgrid[0:CH, 0:CW].astype(np.float32)
    for w_ in wear:
        k = w_[0]
        if k == 'fade':                         # sun on one side: paler, yellower, less contrast
            side, amt = w_[1], w_[2]
            t = {'l': 1 - xx / CW, 'r': xx / CW, 't': 1 - yy / CH, 'b': yy / CH}[side]
            t = np.clip(0.25 + t, 0, 1) ** 1.5 * amt
            pale = rgb * 0.35 + np.array([0.93, 0.88, 0.72]) * 0.65
            rgb = rgb * (1 - t[..., None]) + pale * t[..., None]
        elif k == 'fox':                        # brown age spots
            for _ in range(w_[1]):
                x, y = rng.uniform(0, CW), rng.uniform(0, CH); r = rng.uniform(1.5, 6) * ss
                sp = np.exp(-((xx - x) ** 2 + (yy - y) ** 2) / (2 * r * r)) * rng.uniform(0.15, 0.4)
                rgb = rgb * (1 - sp[..., None]) + np.array([0.55, 0.38, 0.2]) * sp[..., None]
        elif k == 'ring':
            (fx, fy), r = w_[1], w_[2] * ss
            rr = np.hypot(xx - fx * CW, yy - fy * CH)
            wob = 1 + 0.04 * np.sin(np.arctan2(yy - fy * CH, xx - fx * CW) * 3 + seed)
            band = np.exp(-((rr - r * wob) / (2.2 * ss)) ** 2) * 0.45 + np.clip(1 - rr / (r * wob), 0, 1) * 0.05
            gap = (np.sin(np.arctan2(yy - fy * CH, xx - fx * CW) - 1.3 - seed) > 0.85)
            band = band * np.where(gap, 0.25, 1.0)
            rgb = rgb * (1 - band[..., None]) + np.array([0.48, 0.32, 0.17]) * band[..., None]
        elif k == 'damp':                       # a tide mark where it got wet
            (fx, fy), r = w_[1], w_[2] * ss
            n = _noise(CH, CW, CW / 6, seed + 7)
            rr = np.hypot(xx - fx * CW, yy - fy * CH) / r + (n - 0.5) * 0.5
            wet = rr < 1
            rim = np.exp(-((rr - 1) / 0.03) ** 2) * 0.35
            rgb = rgb * (1 - 0.06 * wet[..., None]) - 0.0
            rgb = rgb * (1 - rim[..., None]) + np.array([0.5, 0.4, 0.25]) * rim[..., None]
            blur = cv2.GaussianBlur(rgb.astype(np.float32), (0, 0), 1.6 * ss)
            rgb = np.where(wet[..., None], rgb * 0.5 + blur * 0.5, rgb)
        elif k == 'crease':                     # folded once: a pale ridge, a shadow beside it
            (fx0, fy0), (fx1, fy1) = w_[1], w_[2]
            x0, y0, x1, y1 = fx0 * CW, fy0 * CH, fx1 * CW, fy1 * CH
            L = math.hypot(x1 - x0, y1 - y0); nx, ny = -(y1 - y0) / L, (x1 - x0) / L
            dist = (xx - x0) * nx + (yy - y0) * ny
            ridge = np.exp(-(dist / (1.2 * ss)) ** 2) * 0.5
            valley = np.exp(-((dist - 3 * ss) / (2.5 * ss)) ** 2) * 0.22
            side = np.where(dist > 0, 0.03, 0)
            rgb = rgb * (1 - valley[..., None] - side[..., None]) + ridge[..., None] * (1 - rgb) * 0.8
            al = al * np.where(np.abs(dist) < 0.8 * ss, 0.92, 1.0) * np.clip(1 - np.exp(-(dist / (0.7 * ss)) ** 2) * 0.25 * (_noise(CH, CW, 6 * ss, seed + 9) > 0.6), 0, 1)
        elif k == 'corner':                     # a corner torn away (the plan shows through)
            c, sz = w_[1], w_[2] * ss
            ox = CW if c[1] == 'r' else 0; oy = CH if c[0] == 'b' else 0
            u = np.abs(xx - ox) / sz; v = np.abs(yy - oy) / sz
            n = _noise(CH, CW, 3 * ss, seed + 11) * 0.12 + _noise(CH, CW, 12 * ss, seed + 12) * 0.2
            gone = (u + v + n) < 1.0
            edge = ((u + v + n) < 1.08) & ~gone
            al = np.where(gone, 0, al)
            rgb = np.where(edge[..., None], rgb * 0.75 + 0.2, rgb)          # the torn edge shows the paper's white core
        elif k == 'scorch':
            sides, dep = w_[1], w_[2] * ss
            e = np.full((CH, CW), 1e9, np.float32)
            if 'l' in sides: e = np.minimum(e, xx)
            if 'r' in sides: e = np.minimum(e, CW - xx)
            if 't' in sides: e = np.minimum(e, yy)
            if 'b' in sides: e = np.minimum(e, CH - yy)
            e = e / dep + (_noise(CH, CW, 9 * ss, seed + 13) - 0.5) * 0.9 + (_noise(CH, CW, 3 * ss, seed + 14) - 0.5) * 0.25
            al = np.where(e < 0.15, 0, al)
            burn = np.clip(1 - (e - 0.15) / 0.85, 0, 1) ** 1.6
            rgb = rgb * (1 - burn[..., None] * 0.92) + np.array([0.22, 0.12, 0.05]) * burn[..., None] * 0.92
        elif k == 'holes':                      # burnt through: ragged holes with charred rims
            for (fx, fy, r) in w_[1]:
                r = r * ss
                n = _noise(CH, CW, max(3, r / 2), seed + int(fx * 97))
                q = np.hypot(xx - fx * CW, yy - fy * CH) / r + (n - 0.5) * 0.8
                al = np.where(q < 1, 0, al)
                burn = np.clip(1 - (q - 1) / 0.9, 0, 1) ** 1.5 * (q >= 1)
                rgb = rgb * (1 - burn[..., None] * 0.9) + np.array([0.2, 0.11, 0.04]) * burn[..., None] * 0.9
        elif k == 'thumb':
            (fx, fy) = w_[1]
            cx, cy = fx * CW, fy * CH
            rx, ry = 22 * ss, 30 * ss
            q = ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2
            whorl = 0.5 + 0.5 * np.sin(np.sqrt(((xx - cx) / 1.0) ** 2 + ((yy - cy) / 1.3) ** 2) / (1.4 * ss))
            m = np.clip(1 - q, 0, 1) ** 0.6 * (0.25 + 0.2 * whorl)
            rgb = rgb * (1 - m[..., None]) + np.array([0.2, 0.17, 0.14]) * m[..., None]
    a = np.concatenate([np.clip(rgb * 255, 0, 255), (np.clip(al, 0, 1) * 255)[..., None]], 2).astype(np.uint8)
    img = Image.fromarray(a, 'RGBA')
    if 'glue' in hold:                          # glue went brown under the edges: a darker halo on the page
        pass
    rot = img.rotate(angle, resample=Image.BICUBIC, expand=True)
    RX, RY = rot.size
    ox, oy = int(center[0] * ss - RX / 2), int(center[1] * ss - RY / 2)
    lay = pen.n.layer
    A = np.asarray(rot)[..., 3].astype(np.float32)
    if 'glue' in hold:
        g = cv2.GaussianBlur(cv2.dilate(A, np.ones((9 * ss, 9 * ss), np.uint8)), (0, 0), 3 * ss) * 0.22
        gl = np.zeros((RY, RX, 4), np.uint8); gl[..., :3] = (120, 90, 40); gl[..., 3] = np.clip(g, 0, 255).astype(np.uint8)
        lay.alpha_composite(Image.fromarray(gl), (ox, oy)) if ox >= 0 and oy >= 0 else None
    if shadow:
        off = (5 * ss, 7 * ss) if 'glue' not in hold else (1 * ss, 2 * ss)
        sh = cv2.GaussianBlur(A, (0, 0), (6 if 'glue' not in hold else 2) * ss) * shadow
        sl = np.zeros((RY, RX, 4), np.uint8); sl[..., 3] = np.clip(sh, 0, 255).astype(np.uint8)
        lay.alpha_composite(Image.fromarray(sl), (ox + off[0], oy + off[1]))
    lay.alpha_composite(rot, (ox, oy))
    pen.n.d = ImageDraw.Draw(lay)
    # ---- what holds it
    def P(fx, fy):                              # a point on the card (parts) -> page px, after the turn
        x, y = (fx - 0.5) * cw, (fy - 0.5) * ch
        t = math.radians(-angle)
        return (center[0] + x * math.cos(t) - y * math.sin(t), center[1] + x * math.sin(t) + y * math.cos(t))
    d = pen.n.d
    for h_ in hold:
        if h_ in ('pin', 'pin2'):
            spots = [(0.5, 0.06)] if h_ == 'pin' else [(0.07, 0.07), (0.93, 0.08)]
            for fx, fy in spots:
                x, y = P(fx, fy)
                d.ellipse([(x - 9 + 5) * ss, (y - 9 + 6) * ss, (x + 9 + 5) * ss, (y + 9 + 6) * ss], fill=(0, 0, 0, 80))
                d.ellipse([(x - 9) * ss, (y - 9) * ss, (x + 9) * ss, (y + 9) * ss], fill=(150, 112, 50, 255))
                d.ellipse([(x - 6) * ss, (y - 7) * ss, (x + 2) * ss, (y - 1) * ss], fill=(236, 210, 150, 200))
        elif h_ == 'nail':
            x, y = P(0.5, 0.05)
            d.ellipse([(x - 6 + 3) * ss, (y - 6 + 4) * ss, (x + 6 + 3) * ss, (y + 6 + 4) * ss], fill=(0, 0, 0, 90))
            d.ellipse([(x - 6) * ss, (y - 6) * ss, (x + 6) * ss, (y + 6) * ss], fill=(70, 66, 60, 255))
        elif h_ in ('tape', 'tape1'):
            spots = [(0.12, 0.0, 40), (0.88, 0.0, -38)] if h_ == 'tape' else [(0.5, 0.0, 4)]
            for fx, fy, ta in spots:
                x, y = P(fx, fy)
                tw, th = 90, 30
                strip = Image.new('RGBA', (tw * ss, th * ss), (0, 0, 0, 0))
                sd = ImageDraw.Draw(strip)
                sd.rectangle([0, 0, tw * ss, th * ss], fill=(226, 206, 150, 120))
                sa = np.asarray(strip).astype(np.float32)
                sa[..., 3] *= (0.75 + 0.5 * _noise(th * ss, tw * ss, 8 * ss, seed + int(fx * 100)))
                for e_ in (0, tw * ss - 1):          # torn ends
                    sa[:, max(0, e_ - 3 * ss):e_ + 3 * ss, 3] *= 0.6
                sa[:2 * ss, :, :3] *= 0.85; sa[-2 * ss:, :, :3] *= 0.85
                strip = Image.fromarray(sa.clip(0, 255).astype(np.uint8)).rotate(ta - angle, resample=Image.BICUBIC, expand=True)
                lay.alpha_composite(strip, (int(x * ss - strip.size[0] / 2), int(y * ss - strip.size[1] / 2)))
        elif h_ == 'corners':                   # photo-mount corners: dark paper triangles over each corner
            for fx, fy, sx, sy in ((0, 0, 1, 1), (1, 0, -1, 1), (1, 1, -1, -1), (0, 1, 1, -1)):
                q = 46
                pts = [P(fx - sx * 0.012, fy - sy * 0.016), P(fx + sx * q / cw, fy - sy * 0.016), P(fx - sx * 0.012, fy + sy * q / ch)]
                d.polygon([(x * ss + 3 * ss, y * ss + 4 * ss) for x, y in pts], fill=(0, 0, 0, 70))
                d.polygon([(x * ss, y * ss) for x, y in pts], fill=(58, 44, 34, 245))
                a_, b_ = pts[1], pts[2]
                d.line([(a_[0] * ss, a_[1] * ss), (b_[0] * ss, b_[1] * ss)], fill=(110, 92, 72, 255), width=ss)
    pen.n.d = ImageDraw.Draw(lay)
    xs = [P(fx, fy)[0] for fx in (0, 1) for fy in (0, 1)]; ys = [P(fx, fy)[1] for fx in (0, 1) for fy in (0, 1)]
    box = (min(xs) - 8, min(ys) - 8, max(xs) + 8, max(ys) + 8)
    if lay is not None and hasattr(lay, 'size') is False:
        pass
    return box


def ring(pen, c, r, seed=0, col=(120, 80, 40), alpha=0.35, gap=0.8):
    """A cup ring straight on the page: an uneven brown circle, thicker on one side, broken in a place."""
    ss = pen.n.ss
    rr = random.Random(seed)
    R = int((r + 20) * ss)
    yy, xx = np.mgrid[-R:R, -R:R].astype(np.float32)
    ang = np.arctan2(yy, xx)
    rad = np.hypot(xx, yy) / ss
    wob = r * (1 + 0.025 * np.sin(ang * 2 + rr.random() * 6) + 0.015 * np.sin(ang * 5 + rr.random() * 6))
    thick = 2.2 + 1.8 * (0.5 + 0.5 * np.cos(ang - rr.uniform(0, 6)))
    band = np.exp(-((rad - wob) / thick) ** 2)
    band *= np.where(np.cos(ang - rr.uniform(0, 6)) > gap, 0.15, 1.0)
    inner = np.clip(1 - rad / wob, 0, 1) * 0.08
    a = np.clip(band * alpha + inner * alpha, 0, 1)
    lay = np.zeros((2 * R, 2 * R, 4), np.uint8); lay[..., :3] = col; lay[..., 3] = (a * 255).astype(np.uint8)
    pen.n.layer.alpha_composite(Image.fromarray(lay), (int(c[0] * ss - R), int(c[1] * ss - R)))
    pen.n.d = ImageDraw.Draw(pen.n.layer)


def fold(img, a, b, strength=1.0, seed=0):
    """A crease across the finished page from a to b (page px): a pale ridge, a shadow on one side,
    the ink a little rubbed along it."""
    f = np.asarray(img.convert('RGB')).astype(np.float32) / 255
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    L = math.hypot(b[0] - a[0], b[1] - a[1]); nx, ny = -(b[1] - a[1]) / L, (b[0] - a[0]) / L
    dist = (xx - a[0]) * nx + (yy - a[1]) * ny
    n = _noise(H, W, 30, seed + 3)
    ridge = np.exp(-(dist / 1.4) ** 2) * 0.35 * strength
    valley = np.exp(-((dist - 4) / 4.0) ** 2) * 0.12 * strength
    broad = np.exp(-(dist / 60) ** 2) * np.sign(dist) * 0.025 * strength
    rub = np.exp(-(dist / 3) ** 2) * (n > 0.55) * 0.35 * strength
    paper = cv2.GaussianBlur(f, (0, 0), 6)
    f = f * (1 - rub[..., None]) + np.maximum(f, paper) * rub[..., None]
    f = f * (1 - valley[..., None] - broad[..., None]) + ridge[..., None] * (1 - f) * 0.7
    return Image.fromarray((np.clip(f, 0, 1) * 255).astype(np.uint8))


def bearing(e):
    """Compass bearing (deg, clockwise from page up) of a shot's facing on a rot=0 panel (up = -x, right = +y)."""
    return (180 - e['fac'][2]) % 360


def compass_word(b):
    names = ['N', 'NNE', 'NE', 'ENE', 'E', 'ESE', 'SE', 'SSE', 'S', 'SSW', 'SW', 'WSW', 'W', 'WNW', 'NW', 'NNW']
    return names[int((b + 11.25) // 22.5) % 16]


def shot(n):
    for e in SA.index():
        if e['n'] == n: return e
    raise KeyError(n)


def elevation(img, tint, col, alpha=0.5, line=2.0, seed=0):
    """A rendered subject (vignette view of a building alone) as an architect's elevation: the outline and
    the edges where its faces meet in ink, the walls in a flat watercolour tint, shade a little deeper on the
    faces turned from the light. Cropped to the building. RGBA."""
    import vignette as V
    hit = np.isfinite(img['depth'])
    if not hit.any(): return Image.new('RGBA', (8, 8))
    n_, lab, st, _ = cv2.connectedComponentsWithStats(cv2.dilate(hit.astype(np.uint8), np.ones((5, 5), np.uint8)))
    if n_ > 2:
        big = st[1:, cv2.CC_STAT_AREA].max()
        hit = hit & np.isin(lab, [j for j in range(1, n_) if st[j, cv2.CC_STAT_AREA] >= 0.08 * big])
    edges = np.asarray(V.ink(img, 'line', col, line=line, crease=0.8))[..., 3].astype(np.float32) / 255 * hit
    f = img['f']; r = np.cross(f, (0, 0, 1)); r /= np.linalg.norm(r)
    lv = -0.5 * f - 0.6 * r + np.array([0, 0, 0.5]); lv /= np.linalg.norm(lv)
    shade = np.clip(np.einsum('ijk,k->ij', img['normal'], lv), 0, 1)
    tone = np.where(hit, alpha * (0.75 + 0.45 * (1 - shade)), 0)
    v = 0.85 + 0.3 * _noise(*hit.shape, 30, seed)
    tone = cv2.GaussianBlur((tone * v).astype(np.float32), (0, 0), 1.0) * hit
    rgb = np.zeros(hit.shape + (3,), np.float32) + np.array(tint, np.float32)
    rgb = rgb * (1 - edges[..., None]) + np.array(col, np.float32) * edges[..., None]
    a = np.maximum(tone, edges)
    ys, xs = np.nonzero(hit)
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    out = np.zeros((y1 - y0 + 4, x1 - x0 + 4, 4), np.uint8)
    out[2:-2, 2:-2, :3] = np.clip(rgb[y0:y1, x0:x1], 0, 255).astype(np.uint8)
    out[2:-2, 2:-2, 3] = (np.clip(a[y0:y1, x0:x1], 0, 1) * 255).astype(np.uint8)
    return Image.fromarray(out)


def crayman(pen, c, s, col, width=2.2, seed=0, ring=True):
    """A crayman as a surveyor would note one: a hunched figure with a crayfish's shell, feelers and one big
    pincer arm, small, in a ring like his other signs. c page px, s half-size px."""
    def T(pts): return [(c[0] + x * s, c[1] + y * s) for x, y in pts]
    st = lambda pts, w=width, cl=False: pen.n.stroke(T(pts), w, col, amp=0.15, seed=seed, closed=cl, taper=False)
    body = [(0.05 + 0.32 * math.cos(a) * math.cos(0.5) - 0.5 * math.sin(a) * math.sin(0.5),
             0.12 + 0.32 * math.cos(a) * math.sin(0.5) + 0.5 * math.sin(a) * math.cos(0.5)) for a in np.linspace(0, 2 * math.pi, 22)[:-1]]
    st(body, cl=True)
    for k in (-0.15, 0.1, 0.35):                                # shell plates across the back
        st([(-0.28, k + 0.05), (0.3, k - 0.12)], width * 0.7)
    head = [(0.32 + 0.17 * math.cos(a), -0.5 + 0.15 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 14)[:-1]]
    st(head, cl=True)
    st([(0.45, -0.6), (0.75, -0.85), (1.0, -0.9)], width * 0.6); st([(0.4, -0.63), (0.6, -0.95), (0.8, -1.08)], width * 0.6)
    st([(0.28, -0.1), (0.62, 0.02)], width * 1.2)                # the claw arm
    st([(0.62, 0.02), (0.82, -0.2), (1.05, -0.22), (0.92, -0.05)], width * 1.3)
    st([(0.62, 0.02), (0.85, 0.16), (1.05, 0.12)], width * 1.3)
    st([(-0.15, -0.15), (-0.45, 0.12), (-0.48, 0.36)], width * 0.9)
    st([(0.05, 0.6), (0.15, 1.0)]); st([(-0.18, 0.55), (-0.3, 1.0)])
    if ring:
        pen.n.stroke([(c[0] + 1.3 * s * math.cos(a), c[1] + 1.3 * s * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 40)[:-1]],
                     width * 0.8, col, amp=0.1, seed=seed, closed=True, taper=False)


def mine(pen, c, s, col, seed=0):
    """A thief's quick drawing of a mine: a squat round case, a ring of studs, the trigger plate on top."""
    x, y = c
    pen.n.stroke([(x + s * math.cos(a), y + s * 0.55 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 26)[:-1]], 2.6, col, amp=0.3, seed=seed, closed=True)
    pen.n.stroke([(x + s * math.cos(a), y + s * 0.4 + s * 0.55 * math.sin(a)) for a in np.linspace(0, math.pi, 14)], 2.6, col, amp=0.3, seed=seed + 1, closed=False)
    for a in np.linspace(0, 2 * math.pi, 9)[:-1]:
        px, py = x + s * 0.75 * math.cos(a), y + s * 0.42 * math.sin(a)
        pen.n.d.ellipse([(px - 2) * 2, (py - 2) * 2, (px + 2) * 2, (py + 2) * 2], fill=col + (255,))
    pen.n.d.ellipse([(x - s * 0.3) * 2, (y - s * 0.2) * 2, (x + s * 0.3) * 2, (y + s * 0.1) * 2], fill=col + (255,))
