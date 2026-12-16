"""Screenshots (shots/, from the 2026-12-16 fly-through) turned into pictures a map's maker could have
drawn, faded into the paper. Thief's frames are dark, so each is lifted first (CLAHE on lightness).
Styles:
  ink       - pen lines from the edges, ruled hatching in the shadows (a quick ink sketch)
  wash      - watercolour: soft tinted areas in a few tones plus light pen lines
  charcoal  - smudged tones, grainy, darkest where the scene is darkest
  engraving - a line screen: horizontal lines that thicken in the dark (a printed plate)
  tinted    - the real colours, faded and warmed, like a hand-coloured print
  pencil    - fine grey edges and light shading
shot_image(path, style, size, ink, crop, fade, seed) -> RGBA PIL image (transparent = paper)."""
import os, json, math
import numpy as np, cv2
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
SHOTS = os.path.join(os.path.dirname(HERE), 'shots')


def index():
    return json.load(open(os.path.join(SHOTS, 'index.json')))


def path_of(e):
    return os.path.join(SHOTS, 'm%s' % (e['miss'] if e.get('miss') is not None else 'unplaced'), e['file'])


def _noise(h, w, scale, seed):
    rng = np.random.default_rng(seed)
    s = rng.random((h // scale + 2, w // scale + 2)).astype(np.float32)
    return cv2.resize(s, (w, h), interpolation=cv2.INTER_CUBIC)[:h, :w]


def _lift(bgr):
    lab = cv2.cvtColor(bgr, cv2.COLOR_BGR2LAB)
    l = cv2.createCLAHE(clipLimit=3.0, tileGridSize=(8, 8)).apply(lab[..., 0])
    l = cv2.normalize(l, None, 0, 255, cv2.NORM_MINMAX)
    lab[..., 0] = l
    return cv2.cvtColor(lab, cv2.COLOR_LAB2BGR), l.astype(np.float32) / 255


def fade_mask(h, w, fade=0.18, seed=0, shape='ragged'):
    """1 inside, 0 outside, a soft irregular edge (the picture gives out into the paper)."""
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    if shape == 'oval':
        r = np.hypot((xx - w / 2) / (w / 2), (yy - h / 2) / (h / 2))
        d = 1 - r
    else:                                    # a rounded rectangle with a wandering edge
        dx = np.minimum(xx, w - 1 - xx) / (w / 2); dy = np.minimum(yy, h - 1 - yy) / (h / 2)
        d = np.minimum(dx, dy)
    d = d + (_noise(h, w, max(8, w // 14), seed) - 0.5) * fade * 1.2
    return np.clip(d / max(1e-3, fade), 0, 1)


# ---- hand-drawn versions made by Qwen-Image-Edit (local ComfyUI, art_src/comfy_edit.py), once per shot
# and style, kept in shots/styled/. shot_image uses them when they exist (or when ComfyUI is up to make
# them), else falls back to the filters below.
STYLED = os.path.join(SHOTS, 'styled')
_KEEP = ' Keep exactly the same view, layout and objects. No text, no frame, no border.'
PROMPTS = {
    'ink': 'Redraw image 1 as a hand-drawn pen and ink sketch on plain cream paper: confident black ink outlines, cross-hatching for the shadows, white paper where it is lit.',
    'pencil': 'Redraw image 1 as a soft graphite pencil sketch on plain white paper: light searching lines, gentle smudged shading, much of the paper left blank.',
    'charcoal': 'Redraw image 1 as a rough charcoal drawing on plain pale paper: bold smudged strokes, deep soft blacks in the shadows, rubbed highlights.',
    'engraving': 'Redraw image 1 as an old steel engraving from a printed book: fine parallel and cross-hatched lines in black ink only on white paper, no grey fills.',
    'wash': 'Redraw image 1 as a pen and sepia ink wash sketch on plain cream paper: brown ink lines with loose watery brown washes for the shadows.',
    'tinted': 'Redraw image 1 as an antique hand-coloured print: fine black linework with soft, faded watercolour tints, on old cream paper.',
}


def _n_of(path):
    name = os.path.basename(path)
    for e in index():
        if e['file'] == name: return e['n']
    return None


def styled(path, style, crop=None):
    """Path of the hand-drawn version of this shot in this style, making it if ComfyUI is running.
    crop (x0, y0, x1, y1 as parts of the frame): the shot is cut down FIRST and the cut-down part drawn,
    so a close-up of one thing comes out as sharp as a whole view."""
    n = _n_of(path)
    if n is None or style not in PROMPTS: return None
    tag = '' if not crop else '_c' + '_'.join('%02d' % round(v * 100) for v in crop)
    out = os.path.join(STYLED, '%d_%s%s.png' % (n, style, tag))
    if os.path.exists(out): return out
    if crop:                                         # the cut-down source, scaled up to about a megapixel
        im = cv2.imread(path); H0, W0 = im.shape[:2]
        im = im[int(crop[1] * H0):int(crop[3] * H0), int(crop[0] * W0):int(crop[2] * W0)]
        k = (1.0e6 / (im.shape[0] * im.shape[1])) ** 0.5
        if k > 1: im = cv2.resize(im, None, fx=k, fy=k, interpolation=cv2.INTER_CUBIC)
        os.makedirs(STYLED, exist_ok=True)
        path = os.path.join(STYLED, 'src_%d%s.png' % (n, tag)); cv2.imwrite(path, im)
    try:
        import urllib.request, sys as _s
        urllib.request.urlopen('http://127.0.0.1:8188/system_stats', timeout=2)
        _s.path.insert(0, os.path.dirname(HERE))
        import comfy_edit
        os.makedirs(STYLED, exist_ok=True)
        comfy_edit.run(path, path, out, PROMPTS[style] + _KEEP, seed=7 + n, steps=4, mp=1.0)
        return out if os.path.exists(out) else None
    except Exception as e:
        print('[shotart] no hand-drawn version for', n, style, '-', e)
        return None


def _from_drawing(sp, style, size, ink, crop, fade, seed, shape):
    """A hand-drawn version -> RGBA on transparent paper: the drawing's own paper becomes see-through, so
    it sits on the page's paper (line styles take the page maker's ink; washes and tints keep colour)."""
    im = cv2.imread(sp)
    if crop:
        H0, W0 = im.shape[:2]
        im = im[int(crop[1] * H0):int(crop[3] * H0), int(crop[0] * W0):int(crop[2] * W0)]
    W, H = size
    h0, w0 = im.shape[:2]; ar = W / H
    if w0 / h0 > ar:
        nw = int(h0 * ar); x0 = (w0 - nw) // 2; im = im[:, x0:x0 + nw]
    else:
        nh = int(w0 / ar); y0 = (h0 - nh) // 2; im = im[y0:y0 + nh]
    im = cv2.resize(im, (W, H), interpolation=cv2.INTER_AREA)
    rgb = im[..., ::-1].astype(np.float32)
    g = rgb.mean(2)
    paper = max(np.percentile(g, 97), 60)
    dark = np.clip((paper - g) / (paper * 0.9), 0, 1)
    out = np.zeros((H, W, 4), np.float32)
    if style in ('wash', 'tinted'):
        a = np.clip(dark * 1.25, 0, 1)
        if style == 'tinted': a = np.clip(0.12 + dark * 1.3, 0, 1)
        col = np.clip(255 - (255 - rgb) / np.maximum(a[..., None], 1e-3), 0, 255)   # the colour that, laid at a, gives the drawing
        out[..., :3] = col; out[..., 3] = a
    else:
        if style == 'pencil': ink = (64, 64, 72)
        out[..., :3] = ink; out[..., 3] = np.clip(dark * (1.15 if style != 'pencil' else 1.0), 0, 1)
    out[..., 3] *= fade_mask(H, W, fade, seed, shape)
    o = np.zeros((H, W, 4), np.uint8); o[..., :3] = np.clip(out[..., :3], 0, 255).astype(np.uint8); o[..., 3] = (np.clip(out[..., 3], 0, 1) * 255).astype(np.uint8)
    return Image.fromarray(o)


def shot_image(path, style='ink', size=(560, 360), ink=(30, 22, 16), crop=None, fade=0.18, seed=0,
               tint=(160, 120, 80), shape='ragged', drawn=True):
    if drawn:
        sp = styled(path, style, crop)
        if sp: return _from_drawing(sp, style, size, ink, None, fade, seed, shape)
    bgr = cv2.imread(path)
    if crop:                                 # (x0, y0, x1, y1) as parts of the frame
        H0, W0 = bgr.shape[:2]
        bgr = bgr[int(crop[1] * H0):int(crop[3] * H0), int(crop[0] * W0):int(crop[2] * W0)]
    W, H = size
    # cover the requested size (crop the middle to its aspect)
    h0, w0 = bgr.shape[:2]; ar = W / H
    if w0 / h0 > ar:
        nw = int(h0 * ar); x0 = (w0 - nw) // 2; bgr = bgr[:, x0:x0 + nw]
    else:
        nh = int(w0 / ar); y0 = (h0 - nh) // 2; bgr = bgr[y0:y0 + nh]
    bgr = cv2.resize(bgr, (W, H), interpolation=cv2.INTER_AREA)
    col, L = _lift(bgr)
    lo, hi = np.percentile(L, 2), np.percentile(L, 98)
    L = np.clip((L - lo) / max(1e-3, hi - lo), 0, 1)
    sm = cv2.bilateralFilter((L * 255).astype(np.uint8), 9, 60, 9).astype(np.float32) / 255
    def xdog(sig, p=None, eps=None, phi=None, t=0.012, k=2.5):
        """Outlines only: the dark side of each edge from a difference of Gaussians, at a strength set by
        this picture's own contrast. Returns 1 = paper .. 0 = ink (kept the old name and sense)."""
        D = cv2.GaussianBlur(sm, (0, 0), sig) - cv2.GaussianBlur(sm, (0, 0), sig * 1.6)
        neg = np.clip(-D, 0, None)
        ref = max(np.percentile(neg, 97), 1e-4)
        return 1 - np.clip((neg / ref - 0.35) * k / 1.6, 0, 1)
    rgb = np.zeros((H, W, 3), np.float32) + np.array(ink, np.float32); a = np.zeros((H, W), np.float32)
    dark = 1 - cv2.GaussianBlur(sm, (0, 0), 1.2)
    q = lambda v: np.percentile(dark, v)
    yy, xx = np.mgrid[0:H, 0:W]
    if style == 'ink':
        lines = np.clip(1 - xdog(1.0, eps=0.6), 0, 1)
        h1 = (((xx + yy) % 6) < 1.3) & (dark > q(70))
        h2 = (((xx - yy) % 6) < 1.3) & (dark > q(88))
        a = np.maximum(lines, (h1 | h2).astype(np.float32) * 0.7)
    elif style == 'pencil':
        rgb[:] = (70, 70, 78)
        lines = np.clip(1 - xdog(1.2, p=14, eps=0.65, phi=6), 0, 1) * 0.85
        tone = np.clip((dark - q(45)) / max(1e-3, q(97) - q(45)), 0, 1) ** 1.3 * 0.4
        a = np.maximum(lines, tone * (0.7 + 0.3 * _noise(H, W, 3, seed)))
    elif style == 'charcoal':
        tone = np.clip((dark - q(35)) / max(1e-3, q(98) - q(35)), 0, 1)
        grain = 0.6 + 0.55 * _noise(H, W, 2, seed + 1)
        lines = np.clip(1 - xdog(1.6, p=10, eps=0.6, phi=5), 0, 1)
        a = np.clip(cv2.GaussianBlur(tone, (0, 0), 2.0) * grain * 0.8 + lines * 0.6, 0, 1)
    elif style == 'engraving':
        period = 5.0
        phase = (yy % period) / period
        tone = np.clip((dark - q(25)) / max(1e-3, q(98) - q(25)), 0, 1) ** 1.2
        a = (np.abs(phase - 0.5) < tone * 0.48).astype(np.float32)
        a = np.maximum(a, np.clip(1 - xdog(1.0, eps=0.6), 0, 1) * 0.9)
    elif style == 'wash':
        tone = np.clip((dark - q(30)) / max(1e-3, q(97) - q(30)), 0, 1)
        lvl = np.floor(cv2.GaussianBlur(tone, (0, 0), 4) * 3.0) / 3.0
        washc = np.array(tint, np.float32)
        rgb = washc * (1 - lvl[..., None] * 0.5) + np.array(ink, np.float32) * lvl[..., None] * 0.5
        a = (0.12 + lvl * 0.55) * (0.8 + 0.25 * _noise(H, W, 40, seed))
        lines = np.clip(1 - xdog(1.2, eps=0.6), 0, 1) * 0.9
        rgb = rgb * (1 - lines[..., None]) + np.array(ink, np.float32) * lines[..., None]
        a = np.maximum(a, lines)
    elif style == 'tinted':
        c = col[..., ::-1].astype(np.float32)
        lum = c.mean(2, keepdims=True)
        c = lum + (c - lum) * 0.55                           # less saturated
        c = c * np.array([1.0, 0.93, 0.8]) + np.array([18, 10, 0])
        rgb = c
        a = np.clip(0.35 + (1 - L) * 0.75, 0, 1)
    else:
        raise ValueError(style)
    a = a * fade_mask(H, W, fade, seed, shape)
    out = np.zeros((H, W, 4), np.uint8)
    out[..., :3] = np.clip(rgb, 0, 255).astype(np.uint8); out[..., 3] = (np.clip(a, 0, 1) * 255).astype(np.uint8)
    return Image.fromarray(out)


def sight_mark(pen, P, e, col, length=70, spread=28, seed=0, label=None, font='hand', size=26):
    """Where a picture was drawn from: a dot at the camera on the plan with its field of view as two
    short lines (heading from the shot's facing). Returns the page point."""
    x, y = P.T(e['pos'])
    h = math.radians(e['fac'][2])
    a = P.T((e['pos'][0] + math.cos(h) * 10, e['pos'][1] + math.sin(h) * 10))
    ang = math.atan2(a[1] - y, a[0] - x)
    for s in (-1, 1):
        t = ang + s * math.radians(spread)
        pen.n.stroke([(x, y), (x + math.cos(t) * length, y + math.sin(t) * length)], 2.2, col, amp=0.3, seed=seed + s, closed=False)
    pen.n.d.ellipse([(x - 6) * 2, (y - 6) * 2, (x + 6) * 2, (y + 6) * 2], fill=col + (255,))
    if label:
        pen.n.text((x + math.cos(ang + math.pi) * 26, y + math.sin(ang + math.pi) * 26), label, font, size, col)
    return (x, y)


def shots_on(P, mask, miss, kind=None, margin=20):
    """This mission's shots taken over the drawn part of a panel (by camera position)."""
    out = []
    for e in index():
        if e.get('miss') != miss or e.get('in_wall'): continue
        if kind and e['kind'] != kind: continue
        x, y = P.T(e['pos'])
        m = mask
        if 0 <= int(y) < m.shape[0] and 0 <= int(x) < m.shape[1]:
            r = m[max(0, int(y) - margin):int(y) + margin, max(0, int(x) - margin):int(x) + margin]
            if r.any(): out.append(e)
    return out


# ---- cut-outs (2026-12-16, fourth pass): one thing from a shot, drawn alone on blank paper in the page
# maker's own hand, so the picture's edge is the thing's own outline (no rectangle, no oval, no room).
# The drawing is made once per (shot, key) and kept as shots/styled/<n>_<key>.png.
HANDS = {
    'novice': "a clumsy drawing by an untrained boy who cannot draw well: shaky scratchy graphite lines, "
              "proportions a little off, outlines that wobble and do not quite meet, a few lines gone over twice, "
              "no smooth shading at all, only rough scribbled hatching pressed hard in the darkest part, "
              "no highlights, no reflections, flat and naive",
    'hettie': "a careful, neat drawing in brown ink by a tidy self-taught servant girl: steady thin outlines, "
              "straight edges drawn slowly, small careful hatching in the shadows, a pale flat brown wash laid "
              "only inside the shapes, slightly stiff perspective, nothing loose or splashy",
}


def cut_drawing(n, key, subject, hand, crop=None, seed=0):
    """Path of shot n's <subject> drawn alone in <hand> (a HANDS key or a phrase), made if ComfyUI is up."""
    out = os.path.join(STYLED, '%d_%s.png' % (n, key))
    if os.path.exists(out): return out
    e = [x for x in index() if x['n'] == n][0]
    src = path_of(e)
    if crop:
        im = cv2.imread(src); H0, W0 = im.shape[:2]
        im = im[int(crop[1] * H0):int(crop[3] * H0), int(crop[0] * W0):int(crop[2] * W0)]
        k = (1.0e6 / (im.shape[0] * im.shape[1])) ** 0.5
        if k > 1: im = cv2.resize(im, None, fx=k, fy=k, interpolation=cv2.INTER_CUBIC)
        os.makedirs(STYLED, exist_ok=True)
        src = os.path.join(STYLED, 'src_%d_%s.png' % (n, key)); cv2.imwrite(src, im)
    prompt = ('Draw only the %s from image 1, alone in the middle of a sheet of plain white paper, as %s. '
              'Leave out everything else: no walls, no floor, no ceiling, no background, no shadow on the ground, '
              'no text, no frame, no box around it, no colour (grey pencil only). The white paper fills the whole image to '
              'every edge: no notebook, no spiral binding, no table. Keep its shape and details as in image 1.' % (subject, HANDS.get(hand, hand)))
    import sys as _s
    _s.path.insert(0, os.path.dirname(HERE))
    import comfy_edit
    os.makedirs(STYLED, exist_ok=True)
    comfy_edit.run(src, src, out, prompt, seed=seed or 11 + n, steps=4, mp=1.0)
    return out


def gives_out(h, w, sides, seed=0):
    """1 = kept .. 0 = gone: the drawing gives out towards the named sides ('l','r','t','b': how much of
    the width/height the fade covers), with a wandering edge, and nowhere else."""
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    m = np.ones((h, w), np.float32)
    wob = (_noise(h, w, max(6, min(h, w) // 10), seed) - 0.5)
    for s, f in sides.items():
        d = {'l': xx / w, 'r': 1 - xx / w, 't': yy / h, 'b': 1 - yy / h}[s]
        m *= np.clip((d + wob * f * 0.9) / max(1e-3, f), 0, 1)
    return m


def cut_image(path, ink, height=None, width=None, sides=None, seed=0, keep_tone=False, mirror=False, shake=0.0):
    """A cut-out drawing -> RGBA, trimmed to the drawing itself and scaled to the given height or width.
    The white paper goes see-through, so only the strokes land on the page: in the maker's ink, or with
    keep_tone the drawing's own colours (a wash), un-mixed from its white paper."""
    im = cv2.imread(path)
    if mirror: im = im[:, ::-1]
    rgb = im[..., ::-1].astype(np.float32)
    g = rgb.mean(2)
    paper = max(np.percentile(g, 90), 60)
    dark = np.clip((paper - g - 6) / (paper * 0.85), 0, 1)
    ys, xs = np.nonzero(cv2.morphologyEx((dark > 0.18).astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)))
    pad = 6
    y0, y1 = max(0, ys.min() - pad), min(g.shape[0], ys.max() + pad)
    x0, x1 = max(0, xs.min() - pad), min(g.shape[1], xs.max() + pad)
    dark, rgb = dark[y0:y1, x0:x1], rgb[y0:y1, x0:x1]
    h0, w0 = dark.shape
    k = (height / h0) if height else (width / w0)
    W, H = max(1, int(w0 * k)), max(1, int(h0 * k))
    dark = cv2.resize(dark, (W, H), interpolation=cv2.INTER_AREA)
    rgb = cv2.resize(rgb, (W, H), interpolation=cv2.INTER_AREA)
    if shake:                                # an unsteady hand: lines wander by up to `shake` px
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        dx = (_noise(H, W, 18, seed + 101) - 0.5) * 2 * shake + (_noise(H, W, 5, seed + 103) - 0.5) * shake * 0.5
        dy = (_noise(H, W, 18, seed + 102) - 0.5) * 2 * shake + (_noise(H, W, 5, seed + 104) - 0.5) * shake * 0.5
        dark = cv2.remap(dark, xx + dx, yy + dy, cv2.INTER_LINEAR, borderValue=0)
        rgb = cv2.remap(rgb, xx + dx, yy + dy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        dark = cv2.GaussianBlur(dark, (0, 0), 0.6)
    o = np.zeros((H, W, 4), np.float32)
    if keep_tone:
        # how far each pixel is from the paper in its most-darkened channel = how much colour was laid
        pc = np.array([np.percentile(rgb[..., i], 90) for i in range(3)], np.float32)
        a = np.clip(((pc - rgb) / pc).max(2) * 1.1 - 0.03, 0, 1)
        if shake: a = cv2.GaussianBlur(a, (0, 0), 0.6)
        o[..., :3] = np.clip(255 - (255 - rgb * (255 / pc)) / np.maximum(a[..., None], 1e-3), 0, 255)
    else:
        a = np.clip(dark * 1.2, 0, 1)
        o[..., :3] = ink
    if sides: a = a * gives_out(H, W, sides, seed)
    o[..., 3] = a * 255
    return Image.fromarray(np.clip(o, 0, 255).astype(np.uint8))
