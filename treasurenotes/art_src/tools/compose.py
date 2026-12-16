"""Treasure-note book art compositor. A note = one of the game's own papers + any mix of pieces:
  ('map',  rect, spec)              burnt-ink top-down plan (spec as in noteart.sketch: n, bbox, z, marks, ...)
  ('pic',  rect, path, opts)        an ink drawing (restyled screenshot) soaked into the paper
                                    opts: fade 'soft' | 'oval' | 'ragged' (uneven vignette) | 'cut' (object on bare paper) | 'frame' (inked border)
                                          | 'blot' (ink lobes, dark rim) | 'wash' (ink wash + tide line) | 'dry' (dry brush, angle)
                                          | 'stipple' (dissolves into dots) | 'splatter' (ink spots past the edge)
                                          | 'torn' (hard jagged edge) | 'lean' (fades out towards one side, lean=(x, y))
                                          seed (default: from the note id)
                                          ink (r,g,b), crop (x0,y0,x1,y1 fractions), gain (contrast)
  ('text', (x, y), str, font, size, colour, angle)   hand lettering (captions, labels on pictures)
  ('doodle', kind, (x, y), size, colour)            small drawings: 'ring', 'up', 'circleq', 'x', 'skull', 'arrow'
rects are in book px (1280x960). The engine draws the note's text inside the paper's text box
(TEXTR.BIN, 640x480 px), so pieces must stay out of it."""
import os, sys, io, struct, zipfile, math, zlib
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import noteart as NA
import looks as LK
G, K, MF = NA.G, NA.K, NA.MF

BW, BH = 1280, 960
INK = (46, 27, 12)

PAPERS = {          # vanilla book art folders (thiefee.kpf Remastered art + thief.kpf classic files)
    'parch2': 'parch2', 'parch': 'parch', 'parch3': 'parch3', 'ledger': 'ledger', 'pbook': 'pbook2',
}


def paper(name):
    return Image.open(io.BytesIO(NA.kpf('mods/thiefee.kpf').read('books/%s/BOOK.dds' % PAPERS[name]))).convert('RGBA')


# ---- pieces ------------------------------------------------------------------------------------
def map_piece(rect, spec):
    """Burnt-ink plan rendered for rect (book px) -> (ink image RGB white-bg, size of rect)."""
    rw, rh = rect[2] - rect[0], rect[3] - rect[1]
    f = min(2.0, (G.W - 10) / rw, (G.H - 10) / rh)
    cw, ch = int(rw * f), int(rh * f)
    M = NA.mission(spec['n'])
    sel = dict(bbox=spec['bbox'], z=spec.get('z'))
    if spec.get('rooms'): sel['rooms'] = spec['rooms']
    dry = M.select(medium=1, **sel)
    wet = M.select(medium=2, **sel) if spec.get('water', True) else []
    top = spec.get('top', 40 + 74 * len(spec.get('title', [])))
    r = (24, top, cw - 24, ch - spec.get('bottom', 30))
    P = G.Panel(dry + wet, r, pad=spec.get('pad', 30), rot=spec.get('rot', 0), world=spec['bbox'])
    mw = P.mask(wet, close=3) if wet else np.zeros((G.H, G.W), np.uint8)
    m = cv2.bitwise_or(P.mask(dry, close=spec.get('close', 5)), mw)
    ink = tuple(spec.get('ink', NA.INK)); red = tuple(spec.get('red', NA.RED))
    pen = None
    if spec.get('pen'):                       # the writer's own pen (the map kit's): its line, its ink
        kind = spec['pen']
        pen = LK.S.Pen(kind) if kind in ('ink', 'charcoal', 'pencil') else LK.S.Pen2(kind, col=ink, width=spec.get('width', 4.0))
        if hasattr(pen, 'col'): pen.col = ink
        pen.walls(m, seed=spec.get('seed', 3))
        if len(wet) and hasattr(pen, 'water'): pen.water(mw, seed=4)
        n = pen.n
    else:
        b = G.Burnt()
        b.plan(m, wall_px=max(8, int(spec.get('wall', 2.2) * P.s)), width=spec.get('width', 6), seed=spec.get('seed', 3), min_area=60)
        if len(wet): G.water_hatch(b.core, mw, spacing=20, amp=3, col=G.BURNT, width=2.2, seed=4)
        n = b.notes
    for i, s in enumerate(spec.get('title', [])):
        n.text((cw / 2, 46 + i * 74), s, spec.get('font', 'brush'), int(spec.get('title_size', 54) * f / 1.5), ink, angle=spec.get('title_angle', -1))
    pt = lambda x, y: P.T((x, y))
    edge = cv2.morphologyEx(m, cv2.MORPH_GRADIENT, np.ones((5, 5), np.uint8))
    busy = cv2.dilate(np.maximum(edge, (b.rcore > 0.2).astype(np.uint8) * 255) if pen is None else edge, np.ones((9, 9), np.uint8))[:ch, :cw].copy()
    busy[:40 + 74 * len(spec.get('title', [])), :] = 255                 # keep clear of the title
    for mk in spec.get('marks', []):                                      # and of the circles
        if mk[0] in ('q', 'x', 'dot'):
            cc = pt(mk[1], mk[2]); cv2.circle(busy, (int(cc[0]), int(cc[1])), int(60 * f / 1.5), 255, -1)
    ts = spec.get('ts', 1.0) * f / 1.5       # label size factor (bigger canvases get bigger lettering)
    for mk in spec.get('marks', []):
        k = mk[0]
        if k == 'q':                          # the spot, marked the writer's way
            c = pt(mk[1], mk[2]); rr = (mk[3] if len(mk) > 3 else 40) * f / 1.5
            qs = spec.get('qmark', 'q'); sd = int(abs(c[0]))
            if qs == 'q': n.circle(c, rr, red, 5, seed=sd); n.text(c, '?', 'brush', int(rr * 1.2), red)
            elif qs == 'x':
                q = rr * 0.6
                n.stroke([(c[0] - q, c[1] - q), (c[0] + q, c[1] + q)], 6, red, amp=1, seed=sd, closed=False)
                n.stroke([(c[0] + q, c[1] - q), (c[0] - q, c[1] + q)], 6, red, amp=1, seed=sd + 1, closed=False)
            elif qs == 'ring': n.circle(c, rr * 0.8, red, 4, seed=sd); n.circle(c, rr * 0.9, red, 3, seed=sd + 2)
            elif qs == 'star':
                for a_ in range(4):
                    t_ = a_ * math.pi / 4; q = rr * 0.55
                    n.stroke([(c[0] - q * math.cos(t_), c[1] - q * math.sin(t_)), (c[0] + q * math.cos(t_), c[1] + q * math.sin(t_))], 5, red, amp=0.6, seed=sd + a_, closed=False)
            elif qs == 'dot': n.circle(c, rr * 0.22, red, int(rr * 0.4), seed=sd)
            elif qs == 'blot':
                for a_ in range(5): n.circle((c[0] + math.cos(a_) * rr * 0.12, c[1] + math.sin(a_ * 2) * rr * 0.1), rr * (0.18 + 0.04 * a_), red, int(rr * 0.25), seed=sd + a_)
        elif k == 'x':
            c = pt(mk[1], mk[2]); rr = 18
            n.stroke([(c[0] - rr, c[1] - rr), (c[0] + rr, c[1] + rr)], 6, NA.RED, amp=1, seed=1, closed=False)
            n.stroke([(c[0] + rr, c[1] - rr), (c[0] - rr, c[1] + rr)], 6, NA.RED, amp=1, seed=2, closed=False)
        elif k == 'dot':
            c = pt(mk[1], mk[2]); n.circle(c, 9, NA.RED, 6, seed=3)
        elif k in ('label', 'warn', 'up'):
            c = pt(mk[1], mk[2]); dx, dy = mk[4]
            col, font, size = {'label': (ink, spec.get('font', 'brush'), 36), 'warn': (red, spec.get('wfont', 'hand'), 40), 'up': (tuple(spec.get('up_col', NA.BR)), spec.get('wfont', 'hand'), 40)}[k]
            size = int(size * ts)
            at = place(c, mk[3], font, size, (dx, dy), busy, (cw, ch))
            G.callout(n, (c[0], c[1]), mk[3], at, col=col, size=size, font=font, bend=0.12)
        elif k == 'text':
            c = pt(mk[1], mk[2]); n.text((c[0] + mk[4][0], c[1] + mk[4][1]), mk[3], mk[5] if len(mk) > 5 else spec.get('font', 'brush'), int(32 * ts), ink)
        elif k == 'path':      # dashed route through world points
            pts = [pt(x, y) for x, y in mk[1]]
            n.dots(pts, spacing=18, r=4, col=red, seed=5, closed=False)
        elif k == 'note':
            (u, v), lines, col = mk[1], mk[2], mk[3]
            for i, s in enumerate(lines): n.text((u * f, v * f + i * 54), s, 'hand', int(42 * ts), col, angle=-2)
    if pen is None: img = b.compose(np.ones((G.H, G.W, 3), np.float32)).crop((0, 0, cw, ch)).convert('RGB')
    else: img = LK.S.finish(pen, np.ones((G.H, G.W, 3), np.float32)).crop((0, 0, cw, ch)).convert('RGB')
    return img.resize((rw, rh), Image.LANCZOS)


def place(c, txt, font, size, pref, busy, wh):
    """Pick a spot for a label near point c: the candidate (preferred offset first, then 16 others) whose
    text box covers the least ink/other labels and stays inside the sketch. Marks the chosen box busy."""
    w = G.text_width(txt, font, size) + 16; h = int(size * 1.25 * K.TEXT_SCALE) + 8
    cands = [pref]
    for r in (110, 160, 220, 290):
        for a in range(0, 360, 45):
            cands.append((math.cos(math.radians(a)) * (r + w / 3), math.sin(math.radians(a)) * r))
    best, bs = None, 1e18
    for i, (dx, dy) in enumerate(cands):
        x, y = c[0] + dx, c[1] + dy
        x0, y0, x1, y1 = int(x - w / 2), int(y - h / 2), int(x + w / 2), int(y + h / 2)
        out = max(0, -x0) + max(0, -y0) + max(0, x1 - wh[0]) + max(0, y1 - wh[1])
        cov = busy[max(0, y0):max(0, y1), max(0, x0):max(0, x1)].sum() / 255.0
        sc = cov + out * 400 + i * 15 + math.hypot(dx, dy) * 0.4
        if sc < bs: bs, best = sc, (x, y, x0, y0, x1, y1)
    x, y, x0, y0, x1, y1 = best
    busy[max(0, y0 - 6):max(0, y1 + 6), max(0, x0 - 6):max(0, x1 + 6)] = 255
    return (x, y)


def ink_mask(img, rect, opts):
    """Drawing (dark lines on light) -> ink alpha 0..1 for rect, with the chosen edge treatment."""
    rw, rh = rect[2] - rect[0], rect[3] - rect[1]
    im = img.convert('L')
    if opts.get('crop'):
        x0, y0, x1, y1 = opts['crop']; W, H = im.size
        im = im.crop((int(x0 * W), int(y0 * H), int(x1 * W), int(y1 * H)))
    # fit inside rect, keeping the aspect ratio
    s = min(rw / im.size[0], rh / im.size[1])
    w, h = max(1, int(im.size[0] * s)), max(1, int(im.size[1] * s))
    g = np.asarray(im.resize((w, h), Image.LANCZOS)).astype(np.float32) / 255
    lo, hi = np.percentile(g, 2), np.percentile(g, 98)
    g = np.clip((g - lo) / max(hi - lo, 1e-3), 0, 1)
    a = (1 - g) ** opts.get('gain', 0.75)
    a = np.clip((a - opts.get('floor', 0.06)) / (1 - opts.get('floor', 0.06)), 0, 1)
    fade = opts.get('fade', 'soft')
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    rng = np.random.default_rng(opts.get('seed', 5))
    nse = cv2.resize(cv2.GaussianBlur(rng.standard_normal((18, 18)).astype(np.float32), (0, 0), 2), (w, h))
    nx, ny = (xx - w / 2) / (w * 0.5), (yy - h / 2) / (h * 0.5)          # -1..1 across the picture

    def norm(pw):                                    # 0 at the centre, 1 at the edge (pw 2 = oval, high = box)
        return (np.abs(nx) ** pw + np.abs(ny) ** pw) ** (1 / pw)

    def fbm(base, octaves, stretch=(1, 1), fall=0.55):
        """Smooth noise with detail at several sizes, std ~1. stretch (x, y) > 1 = finer along that axis."""
        tot = np.zeros((h, w), np.float32); amp = 1.0
        for o in range(octaves):
            gx, gy = max(2, int(base * stretch[0] * 2 ** o)), max(2, int(base * stretch[1] * 2 ** o))
            g = rng.standard_normal((gy, gx)).astype(np.float32)
            tot += cv2.resize(g, (w, h), interpolation=cv2.INTER_CUBIC) * amp
            amp *= fall
        return tot / (tot.std() + 1e-6)

    def step(t, soft):
        return np.clip(t / soft, 0, 1)

    if fade == 'soft':
        r = np.maximum(np.abs(xx - w / 2) / (w * 0.5), np.abs(yy - h / 2) / (h * 0.5))
        a *= np.clip((1 - r + nse * 0.12) / 0.16, 0, 1)
    elif fade == 'oval':
        r = np.sqrt(((xx - w / 2) / (w * 0.5)) ** 2 + ((yy - h / 2) / (h * 0.5)) ** 2)
        a *= np.clip((1 - r + nse * 0.15) / 0.22, 0, 1)
    elif fade == 'ragged':      # torn-looking, uneven vignette: the drawing just stops, like a sketch on a page
        nse2 = cv2.resize(cv2.GaussianBlur(rng.standard_normal((9, 9)).astype(np.float32), (0, 0), 1.2), (w, h))
        r = (np.abs((xx - w / 2) / (w * 0.5)) ** 3.2 + np.abs((yy - h / 2) / (h * 0.5)) ** 3.2) ** (1 / 3.2)
        a *= np.clip((1 - r + nse * 0.10 + nse2 * 0.14) / 0.34, 0, 1) ** 1.3
    elif fade == 'blot':        # ink soaked into the paper in lobes: a wobbly, fairly crisp edge, darker at the rim
        t = 0.88 - norm(2.6) + fbm(3, 4) * 0.11
        edge = step(t, 0.035)
        rim = np.exp(-((t - 0.02) / 0.035) ** 2) * (t > 0)
        a = np.maximum(a * edge, rim * opts.get('rim', 0.3))
    elif fade == 'wash':        # a thin wash of ink behind the drawing, drying to a tide line at its edge
        t = 0.9 - norm(2.2) + fbm(2, 5, fall=0.6) * 0.12
        edge = step(t, 0.05)
        body = (0.10 + 0.06 * fbm(5, 3)) * step(t, 0.12)
        rim = np.exp(-((t - 0.015) / 0.025) ** 2) * (t > 0) * 0.32
        a = np.maximum(a * edge, np.clip(body, 0, 1)) + rim * (1 - a)
    elif fade == 'dry':         # dry brush: the edge breaks into streaks along the strokes
        ang = opts.get('angle', 0)
        rx, ry = nx * math.cos(ang) + ny * math.sin(ang), -nx * math.sin(ang) + ny * math.cos(ang)
        t = 0.95 - (np.abs(rx) ** 3 + np.abs(ry) ** 3) ** (1 / 3) + fbm(3, 3) * 0.06
        streak = cv2.resize(rng.standard_normal((int(h / 3), 6)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC)
        if ang:
            M = cv2.getRotationMatrix2D((w / 2, h / 2), math.degrees(ang), 1.0)
            streak = cv2.warpAffine(streak, M, (w, h), borderMode=cv2.BORDER_REFLECT)
        a *= step(t + streak * 0.11, 0.07) * step(t + 0.05, 0.05)
    elif fade == 'stipple':     # the pen runs dry: the edge dissolves into dots
        t = 0.95 - norm(3.0) + fbm(3, 3) * 0.08
        dots = cv2.GaussianBlur(rng.random((h, w)).astype(np.float32), (0, 0), 2.2)
        dots = (dots - dots.mean()) / (dots.std() + 1e-6)
        keep = step(t * 3.0 + dots * 0.7 - 0.35, 0.2)
        a *= keep * step(t + 0.04, 0.04)
    elif fade == 'splatter':    # a ragged edge with flicks and spots of ink thrown past it
        t = 0.88 - norm(3.0) + fbm(3, 4) * 0.10
        a *= step(t, 0.18) ** 1.2
        sp = np.zeros((h, w), np.uint8)
        for _ in range(opts.get('spots', 70)):
            th = rng.uniform(0, 2 * math.pi)
            d = rng.uniform(0.82, 1.06)
            px, py = w / 2 + math.cos(th) * d * w * 0.5, h / 2 + math.sin(th) * d * h * 0.5
            rr = max(1, int(abs(rng.normal(0, 1)) * 4 + 1))
            cv2.circle(sp, (int(px), int(py)), rr, 255, -1, cv2.LINE_AA)
            if rng.random() < 0.25:                  # a flick: a short tail away from the drawing
                L = rng.uniform(8, 30)
                cv2.line(sp, (int(px), int(py)), (int(px + math.cos(th) * L), int(py + math.sin(th) * L)), 255, max(1, rr // 2), cv2.LINE_AA)
        sp = sp.astype(np.float32) / 255 * opts.get('spot_ink', 0.75)
        a = np.maximum(a, sp)
    elif fade == 'torn':        # a hard, jagged edge, as if the drawing were torn from a bigger sheet
        t = 0.88 - norm(4.0) + fbm(4, 6, fall=0.65) * 0.06
        a *= step(t, 0.012)
    elif fade == 'lean':        # heavy on one side, fading out a long way towards the other
        lx, ly = opts.get('lean', (rng.uniform(-1, 1), rng.uniform(-1, 1)))
        ln = math.hypot(lx, ly) or 1; lx, ly = lx / ln, ly / ln
        along = (nx * lx + ny * ly)                  # -1 (heavy side) .. 1 (fading side)
        t = 0.95 - norm(3.0) + fbm(3, 4) * 0.09
        a *= step(t, 0.14) * np.clip((0.8 - along) + fbm(2, 3) * 0.08, 0, 1) ** 1.5
    elif fade == 'cut':         # object on bare paper: only soften whatever edge the drawing left
        r = (np.abs((xx - w / 2) / (w * 0.5)) ** 4 + np.abs((yy - h / 2) / (h * 0.5)) ** 4) ** 0.25
        a *= np.clip((1 - r + nse * 0.08) / 0.18, 0, 1)
    elif fade == 'frame':
        r = np.maximum(np.abs(xx - w / 2) / (w * 0.5), np.abs(yy - h / 2) / (h * 0.5))
        a *= np.clip((1 - r) / 0.02, 0, 1)
    if fade not in ('soft', 'oval', 'ragged', 'cut', 'frame'):   # never reach the picture's own straight border
        a *= step(1 - np.maximum(np.abs(nx), np.abs(ny)), 0.05)
    a = np.clip(a, 0, 1)
    out = np.zeros((rh, rw), np.float32)
    ox, oy = (rw - w) // 2, (rh - h) // 2
    out[oy:oy + h, ox:ox + w] = a
    return out, (rect[0] + ox, rect[1] + oy, rect[0] + ox + w, rect[1] + oy + h)


# ---- doodles ------------------------------------------------------------------------------------
def doodle(cv, kind, xy, size, col):
    x, y = xy; s = size
    if kind == 'ring':
        cv.circle((x, y), s * 0.45, col, 5, seed=2); cv.circle((x, y), s * 0.30, col, 3, seed=3)
        cv.stroke([(x - s * 0.15, y - s * 0.42), (x, y - s * 0.62), (x + s * 0.15, y - s * 0.42)], 4, col, amp=1, seed=4)
        cv.text((x + s * 0.75, y - s * 0.55), '!', 'brush', int(s * 0.6), col)
    elif kind == 'up':
        cv.arrow((x, y + s * 0.6), (x, y - s * 0.6), col, 6, seed=3, bend=0.05)
        cv.text((x + s * 0.55, y), 'UP!', 'brush', int(s * 0.45), col)
    elif kind == 'circleq':
        cv.circle((x, y), s * 0.5, col, 5, seed=7); cv.text((x, y), '?', 'brush', int(s * 0.62), col)
    elif kind == 'x':
        r = s * 0.35
        cv.stroke([(x - r, y - r), (x + r, y + r)], 7, col, amp=1, seed=1, closed=False)
        cv.stroke([(x + r, y - r), (x - r, y + r)], 7, col, amp=1, seed=2, closed=False)
    elif kind == 'bottle':
        w = s * 0.22
        cv.stroke([(x - w, y + s * 0.5), (x - w, y - s * 0.1), (x - w * 0.4, y - s * 0.3), (x - w * 0.4, y - s * 0.55),
                   (x + w * 0.4, y - s * 0.55), (x + w * 0.4, y - s * 0.3), (x + w, y - s * 0.1), (x + w, y + s * 0.5)], 5, col, amp=1, seed=5)
    elif kind == 'underline':
        cv.stroke([(x - s, y), (x + s, y - 4)], 5, col, amp=1.2, seed=9, closed=False)


HANDS = {   # writer's hand -> (font file in art_src/fonts, base size at 1280x960, line spacing)
    'thief':   ('j.d.ttf', 34, 1.32),                  # the game's own book hand
    'hand':    ('Caveat-Regular.ttf', 40, 1.18),
    'calli':   ('Quintessential-Regular.ttf', 36, 1.22),
    'delphin': ('Delphin-Two.otf', 38, 1.2),
    'fuzzy':   ('FuzzyBubbles-Bold.ttf', 31, 1.3),
    'zeyada':  ('Zeyada.ttf', 46, 1.05),
    'reenie':  ('ReenieBeanie.ttf', 44, 1.05),
    'rocksalt': ('RockSalt-Regular.ttf', 26, 1.5),
    'nothing': ('NothingYouCouldDo.ttf', 32, 1.35),
    'apple':   ('HomemadeApple-Regular.ttf', 28, 1.55),
    'gochi':   ('GochiHand-Regular.ttf', 36, 1.2),
    'architect': ('ArchitectsDaughter-Regular.ttf', 30, 1.35),
    'fraktur': ('UnifrakturMaguntia-Book.ttf', 34, 1.25),
    'imfell':  ('IMFeENrm28P.ttf', 34, 1.22),
    'marcellus': ('Marcellus-Regular.ttf', 30, 1.3),
}
TEXT_INK = (34, 20, 10)


def wrap(draw, text, ft, width):
    lines = []
    for para in text.split(chr(10)):
        if not para.strip(): lines.append(''); continue
        cur = ''
        for w in para.split(' '):
            t = (cur + ' ' + w) if cur else w
            if draw.textlength(t, font=ft) <= width or not cur: cur = t
            else: lines.append(cur); cur = w
        lines.append(cur)
    return lines


def bake_text(img, note):
    """Write the note's words into its text box in the writer's hand and ink, shrinking the size until it
    fits. note options: ink (rgb), jitter (px a line wanders), tilt (deg, the whole block), pencil (grainy
    grey graphite), trail (the last lines slope down and fade: a hand giving out)."""
    import random
    fname, size, lh = HANDS[note.get('hand', 'thief')]
    path = os.path.join(G.HERE, 'fonts', fname)
    x0, y0, x1, y1 = [v * 2 for v in note['textr']]
    x0 += 8; y0 += 6; x1 -= 8; y1 -= 6
    text = note['text'] if isinstance(note['text'], str) else note['text'][0]
    lay = Image.new('RGBA', img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    sz = note.get('text_size', size)
    while True:
        ft = ImageFont.truetype(path, sz)
        lines = wrap(d, text, ft, x1 - x0)
        step = sz * lh
        if len(lines) * step <= (y1 - y0) or sz <= 18: break
        sz -= 1
    rnd = random.Random(hash(note['id']) & 0xffff)
    ink = tuple(note.get('ink', TEXT_INK)); jit = note.get('jitter', 2.0)
    trail = note.get('trail', 0); nl = len([l for l in lines if l])
    y = y0; drift = 0.0; k = 0
    for ln in lines:
        if ln:
            al = 235
            if trail and k >= nl - trail:                     # the hand giving out
                t = (k - (nl - trail) + 1) / trail
                al = int(235 * (1 - 0.55 * t)); drift += sz * 0.25 * t
            d.text((x0 + rnd.uniform(-jit, jit), y + drift + rnd.uniform(-jit, jit) * 0.6), ln, font=ft, fill=ink + (al,))
            k += 1
        y += step
    if note.get('tilt'):
        lay = lay.rotate(note['tilt'], resample=Image.BICUBIC, center=((x0 + x1) / 2, (y0 + y1) / 2))
    if note.get('pencil'):                                    # graphite: grainy, never solid
        A = np.asarray(lay).astype(np.float32).copy()
        rng = np.random.default_rng(7)
        A[..., 3] *= np.clip(0.55 + 0.6 * rng.random(A.shape[:2]), 0, 1)
        lay = Image.fromarray(A.astype(np.uint8))
    lay = lay.filter(ImageFilter.GaussianBlur(0.35 if not note.get('pencil') else 0.6))
    out = Image.alpha_composite(img.convert('RGBA'), lay)
    return out, sz, len(lines) * step > (y1 - y0)


# ---- the note -----------------------------------------------------------------------------------
def build(note, outdir=None, preview=None):
    look = note.get('look')
    if look: base, pmask = LK.sheet(look, note['id'])
    else: base = paper(note['paper'])
    a = np.asarray(base).astype(np.float32)
    cv = K.Canvas(BW, BH)
    for p in note['pieces']:
        k = p[0]
        if k == 'map':
            rect = p[1]; ink = np.asarray(map_piece(rect, p[2])).astype(np.float32) / 255
            reg = a[rect[1]:rect[3], rect[0]:rect[2], :3]
            a[rect[1]:rect[3], rect[0]:rect[2], :3] = reg * ink ** 1.1
        elif k == 'pic':
            rect, path, opts = p[1], p[2], (p[3] if len(p) > 3 else {})
            opts = dict(opts); opts.setdefault('seed', zlib.crc32(note['id'].encode()) % 100000)
            m, r2 = ink_mask(Image.open(path), rect, opts)
            col = np.array(opts.get('ink', INK), np.float32)
            op = opts.get('opacity', 0.96)
            reg = a[rect[1]:rect[3], rect[0]:rect[2], :3]
            a[rect[1]:rect[3], rect[0]:rect[2], :3] = reg * (1 - m[..., None] * op) + col * m[..., None] * op
            if opts.get('fade') == 'frame':
                x0, y0, x1, y1 = r2
                cv.stroke([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], 5, opts.get('ink', INK), amp=1.2, seed=11)
        elif k == 'text':
            cv.text(p[1], p[2], p[3], p[4], p[5], angle=p[6] if len(p) > 6 else 0)
        elif k == 'doodle':
            doodle(cv, p[1], p[2], p[3], p[4])
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA')
    lay = cv.layer.resize((BW, BH), Image.LANCZOS)
    img = Image.alpha_composite(img.convert('RGBA'), lay)
    img, note['_size'], note['_over'] = bake_text(img, note)
    if look and look.get('wear'): img = LK.wear(img, look['wear'], pmask, seed=look.get('seed', 0))
    img.putalpha(base.getchannel('A'))
    if outdir: write(img, note, outdir)
    if preview: show(img, note, preview)
    return img


def write(img, note, outdir):
    os.makedirs(outdir, exist_ok=True)
    MF.dds_plain(img, os.path.join(outdir, 'BOOK.dds'))      # opaque paper: DXT1, one level
    open(os.path.join(outdir, 'BOOK.mtl'), 'w').write('ui_scale 640 480\n')
    img.convert('RGB').resize((640, 480), Image.LANCZOS).quantize(256, method=Image.Quantize.MEDIANCUT).save(os.path.join(outdir, 'BOOK.PCX'))
    open(os.path.join(outdir, 'TEXTR.BIN'), 'wb').write(struct.pack('<4H', *note['textr']))
    # The page-turn regions (BOOKR.BIN, from the vanilla paper the layout came from) need their four
    # pictures (normal + lit, left and right). They're cut from this note's own image, at the size the
    # engine expects (ui_scale = region rounded up to 4; dds at 2x, mipped; pcx at 1x): the note looks the
    # same whichever is drawn, and our dark margins pack to almost nothing (the copied vanilla ones were
    # ~430 KB a note).
    src = PAPERS[note['look'].get('frame', 'parch') if note.get('look') else note['paper']]
    t = NA.kpf('thief.kpf')
    lower = {nm.lower(): nm for nm in t.namelist()}
    rb = t.read(lower[('books/%s/BOOKR.BIN' % src).lower()])
    open(os.path.join(outdir, 'BOOKR.BIN'), 'wb').write(rb)
    r = struct.unpack('<%dH' % (len(rb) // 2), rb)
    rgb = img.convert('RGB')
    for k in range(4):
        x0, y0, x1, y1 = r[(k % 2) * 4:(k % 2) * 4 + 4]
        w, h = x1 - x0, y1 - y0
        W, H = (w + 3) // 4 * 4, (h + 3) // 4 * 4
        cut = rgb.crop((x0 * 2, y0 * 2, x0 * 2 + W * 2, y0 * 2 + H * 2))
        MF.dds_mipped(cut, os.path.join(outdir, 'BOOKR%03d.dds' % k), 'DXT1')
        MF.pcx(cut, os.path.join(outdir, 'BOOKR%03d.PCX' % k), size=(w, h))
        open(os.path.join(outdir, 'BOOKR%03d.mtl' % k), 'w').write('ui_scale %d %d' % (W, H))


def show(img, note, path):
    img.convert('RGB').save(path)
    return note.get('_over', False)
