"""the Winter Passages (Return to the Cathedral) by a Hammerite brother, kept as a page of the
cloister's own book: neat black ink on parchment, a blackletter heading and rubrics in red, a plain old
book hand (IM Fell), every stair drawn, the Hammer marking each way up.
Pass 3 (2026-12-16): the chapels and the bathhouse that stand over the passages drawn in red dashes with
their names, so each way up shows where it comes out; the still room and the shrine (its statue pressed
into a red wax seal, from the statue's own model) marked. (2026-12-16: the painted-wall line and its scrape removed - Renault gives that secret away on Expert.) Two
pictures: a printed engraving of the cathedral front (shot 19) pasted in, its edge scorched and holed
(the book was near a fire), and the cloister yard (shot 22) as a small painting in a ruled red frame,
done on the page by the brother himself.
Lore/doodle pass (2026-12-18): the Hammer with its light, small, under the moulds on St. Tennor's casting floor,
and the saint's story in red inside St. Tennor's footprint beside it (the part over the still room: the only
bare paper inside the footprint)."""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'styles'))   # the page kit
import kit as S, frag as G, inkmap as K, vignette as V, shotart as SA, helpers_b as B, bestiary as BE, tips_b as T, tips_d as TD
import cv2, numpy as np
from PIL import Image, ImageDraw

M = G.Mission(11)
tun = M.select(rooms=r'^Tunnels')
ABOVE = [('St_Jenels', "ST. JENEL'S"), ('St_Tenors', "ST. TENNOR'S"), ('St_Vales', "ST. VALE'S"), ('Bathhouse', 'THE BATHHOUSE')]
above = {k: M.select(rooms=r'^%s( \||$)' % k) for k, _ in ABOVE}
P = G.Panel(tun, (600, 300, 1560, 1290), pad=10, world=(-168, -16, -56, 82))
INK, RUB = (18, 14, 12), (150, 30, 20)
FT = 'fell'
pen = S.Pen2('neat', col=INK, width=3.4)
mt = P.mask(tun, close=2)
pen.walls(mt, seed=11)
lay0 = S.Layout(pen, plan=mt)
S.levels(pen, P, 11, tun, M, 3, INK, FT, 24, lay=lay0, ladder_word='', lift_word='', max_labels=0)

# what stands above: each building's ground floor in red dashes (drawn on the notes layer: not walls)
foot = {}
DM = np.zeros((G.H, G.W), np.uint8)
for k, name in ABOVE:
    ps = above[k]
    if not ps: continue
    zmin = min(p['z'] for p in ps)
    m = P.mask([p for p in ps if p['z'] < zmin + 12], close=9)
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((25, 25), np.uint8))
    foot[k] = m
    for c in K.contours(m, eps=2.5, min_area=600):
        pts = K.wobble(c, 0.3, 3, step=4)
        for j in range(0, len(pts) - 3, 6):
            pen.n.d.line([(q[0] * 2, q[1] * 2) for q in pts[j:j + 3]], fill=RUB + (200,), width=4)
            cv2.polylines(DM, [np.array(pts[j:j + 3], np.int32)], False, 1, 5)
lay = S.Layout(pen, plan=mt)
lay.occ = np.maximum(np.maximum(lay.occ, lay0.occ), DM); lay.ii = None
for k, name in ABOVE:
    if k not in foot or k == 'Bathhouse': continue          # (the bathhouse is named by its way up)
    ys, xs = np.nonzero(foot[k])
    B.place_clear(lay, (xs.mean(), ys.mean()), name, FT, (30, 26, 22), RUB, search=140)

lay.place((1104, 170), 'The Winter Passages', 'fraktur', 72, RUB, search=0)
lay.place((1104, 245), 'beneath the cloister, for the brothers when the snow lies deep', FT, 32, INK, search=0)

# fourth pass (2026-12-16): the engraving cut out of its book along the building's own line, then scorched;
# the cloister-yard painting gone, a rubbing of the brass before the shrine in its place (shot 20)
def cut_round(art, margin=10, paper_col=(226, 214, 186), seed=0):
    """The print on a scrap cut round its own outline in straight scissor cuts (opaque)."""
    a = np.asarray(art)[..., 3]
    h, w = a.shape; M_ = margin + 4
    m = np.zeros((h + 2 * M_, w + 2 * M_), np.uint8); m[M_:M_ + h, M_:M_ + w] = (a > 30).astype(np.uint8) * 255
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((31, 31), np.uint8))
    m = cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * margin + 1, 2 * margin + 1)))
    cs, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    poly = cv2.approxPolyDP(max(cs, key=cv2.contourArea), 6, True)
    sh = np.zeros_like(m); cv2.fillPoly(sh, [poly.astype(np.int32)], 255)
    base = np.ones(m.shape + (3,), np.float32) * np.array(paper_col, np.float32)
    base *= (0.95 + 0.06 * K.noise(m.shape[0], m.shape[1], 60, seed))[..., None]
    card = Image.fromarray(base.clip(0, 255).astype(np.uint8)).convert('RGBA')
    card.alpha_composite(art, (M_, M_))
    o = np.asarray(card).copy(); o[..., 3] = sh
    return Image.fromarray(o)
eng = SA.cut_image(SA.cut_drawing(19, 'facade_print', 'cathedral front', 'engraving'), INK, width=400, seed=19)
card = cut_round(eng, seed=19)
card = B.scorch(card, side='r', depth=70, seed=4)
a = np.asarray(card).copy(); hh, ww = a.shape[:2]
for (hx, hy, hr) in ((0.86, 0.36, 14), (0.93, 0.66, 9), (0.8, 0.86, 7)):     # holes burnt through, browned round
    yy, xx = np.mgrid[0:hh, 0:ww].astype(np.float32)
    n = K.noise(hh, ww, 6, int(hx * 100))
    d = np.hypot(xx - hx * ww, yy - hy * hh) - hr * (0.7 + 0.6 * n)
    ring = np.clip(1 - d / 16, 0, 1) * (d > 0)
    a[..., :3] = (a[..., :3] * (1 - ring[..., None] * 0.85) + np.array([40, 24, 12]) * ring[..., None] * 0.85).astype(np.uint8)
    a[..., 3] = np.where(d <= 0, 0, a[..., 3])
card = Image.fromarray(a)
EX, EY = 385, 312                   # (tips pass: up into the top corner, the margin below is the haunts')
cw, ch = B.place_card(pen, card, (EX, EY), angle=-2)
lay.block((EX - cw / 2 - 10, EY - ch / 2 - 10, EX + cw / 2 + 10, EY + ch / 2 + 10))
lay.place((EX, EY + ch / 2 + 34), 'The Cathedral, before it was shut', FT, 30, INK, search=30)

def rubbing(path, height, seed=0, col=(22, 18, 16)):
    """A heelball rubbing of a floor brass: wax laid in slanting strokes over the plate, the engraved lines
    left as bare paper, the strokes running past the plate's edge here and there, thinner at the foot."""
    im = cv2.imread(path); hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV)
    plate = ((hsv[..., 1] > 90) & (hsv[..., 2] > 60)).astype(np.uint8)
    plate = cv2.morphologyEx(plate, cv2.MORPH_CLOSE, np.ones((15, 15), np.uint8))
    ys, xs = np.nonzero(plate); y0, y1, x0, x1 = ys.min(), ys.max(), xs.min(), xs.max()
    v = hsv[y0:y1, x0:x1, 2].astype(np.float32); pl = plate[y0:y1, x0:x1].astype(np.float32)
    k = height / v.shape[0]; Wd, Hd = int(v.shape[1] * k), int(height)
    v = cv2.resize(v, (Wd, Hd), interpolation=cv2.INTER_AREA); pl = cv2.resize(pl, (Wd, Hd), interpolation=cv2.INTER_AREA)
    loc = cv2.GaussianBlur(v, (0, 0), 7)
    line = np.clip((0.8 - v / np.maximum(loc, 1)) / 0.12, 0, 1)              # cut lines: well darker than round them
    line = cv2.morphologyEx(line, cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))
    pad = 18; Hc, Wc = Hd + 2 * pad, Wd + 2 * pad
    wax = np.zeros((Hc, Wc), np.float32); wax[pad:pad + Hd, pad:pad + Wd] = pl * (1 - line)
    yy, xx = np.mgrid[0:Hc, 0:Wc].astype(np.float32)
    rng = np.random.default_rng(seed)
    strokes = 0.86 + 0.14 * np.sin((xx * 0.8 + yy * 0.5) * 0.9 + K.noise(Hc, Wc, 7, seed) * 5)     # slanting crayon strokes
    over = np.zeros((Hc, Wc), np.float32)                                         # strokes run past the plate
    for _ in range(7):
        side = rng.choice([0, 0, 2, 3]); t = rng.uniform(0.05, 0.95)
        cx, cy = [(pad + t * Wd, pad), (pad + t * Wd, pad + Hd), (pad, pad + t * Hd), (pad + Wd, pad + t * Hd)][side]
        cv2.ellipse(over, (int(cx), int(cy)), (int(rng.uniform(14, 34)), int(rng.uniform(3, 6))), 32, 0, 360, 0.8, -1)
    wax = np.maximum(wax, cv2.GaussianBlur(over, (0, 0), 1.5) * (1 - cv2.dilate((wax > 0.3).astype(np.float32), np.ones((3, 3)))))
    foot = np.clip(1.25 - yy / Hc * 0.6, 0.55, 1)                                # pressed less hard at the foot
    a = np.clip(wax * strokes * foot * (0.85 + 0.25 * K.noise(Hc, Wc, 3, seed + 1)), 0, 1)
    # he stopped part-way: each slanting stroke starts and ends on its own, so the wax gives out along a
    # ragged diagonal and the lower corner of the brass was never taken
    sp = xx * 0.8 + yy * 0.5; band = np.floor((xx * 0.5 - yy * 0.8) / 8).astype(int)
    b0 = band.min(); nb = band.max() - b0 + 1
    s0, s1 = sp.min(), sp.max()
    st = s0 + np.clip(rng.normal(0, 14, nb), -10, 40)
    en = s0 + (s1 - s0) * 0.62 + np.cumsum(rng.normal(0, 9, nb)) * 0.6 + rng.uniform(-45, 45, nb)
    cov = np.clip((sp - st[band - b0]) / 8, 0, 1) * np.clip((en[band - b0] - sp) / 26, 0, 1) ** 1.4   # the crayon lifts off
    cov = cv2.GaussianBlur(cov, (0, 0), 1.6)
    a = a * cov
    o = np.zeros((Hc, Wc, 4), np.uint8); o[..., :3] = col; o[..., 3] = (a * 235).astype(np.uint8)
    return Image.fromarray(o)
rub = rubbing(SA.cut_drawing(20, 'brass_brother', 'brass memorial plate', 'outline'), 350, seed=20)
YX, YY = 1890, 680                  # (tips pass: a little right, for the note on the burning shade)
pen.n.layer.alpha_composite(rub.resize((rub.width * 2, rub.height * 2), Image.LANCZOS), (int((YX - rub.width / 2) * 2), int((YY - rub.height / 2) * 2)))
pen.n.d = ImageDraw.Draw(pen.n.layer)
lay.block((YX - rub.width / 2 - 10, YY - rub.height / 2 - 10, YX + rub.width / 2 + 10, YY + rub.height / 2 + 10))
lay.place_lines((YX, YY + rub.height / 2 + 50), ['The brass before the Shrine,', 'taken in heelball'], FT, 30, INK, search=30)
# the Hammer at each way up, and where it leads
ways = [((-42, 11), 'Up to the bathhouse'), ((-77, 34), "Ladder up to St. Jenel's"), ((-161, 46), "Up to St. Vale's"), ((-111, -9), "The lift up to St. Tennor's")]
for w, txt in ways:
    c = P.T(w); S.hammer2(pen, (c[0], c[1] - 30), RUB, 16); lay.block((c[0] - 18, c[1] - 54, c[0] + 18, c[1] - 8))
CEN = np.array(P.T((-100, 15)))
for w, txt in ways:
    q = np.array(P.T(w)); dv = q - CEN; dv = np.array([np.sign(dv[0]) * 1.0, dv[1] / (abs(dv[0]) + 1e-6) * 0.5])
    dv = dv / (np.linalg.norm(dv) + 1e-6)
    near = tuple(q + dv * 300) if w != (-161, 46) else (q[0] + 330, q[1] + 30)
    B.note(lay, (P.T(w)[0], P.T(w)[1] - 40), txt, near, FT, (32, 28), INK, search=160, seed=int(abs(w[0])), width=2.2, bend=0.12, outside=True)

# the shrine: its statue pressed into red wax; the still room
sc = V.Scene(11, (-47, 46, -21), 3, walls=False, only='HammerStatue')
sv = sc.view((-33, 40, -15), (-47, 46, -17), fov=40, size=(240, 240))
seal = V.icon_image(sv, 'seal', 64, col=INK)
sp = P.T((-48, 38))
pen.n.layer.alpha_composite(seal.resize((128, 128), Image.LANCZOS), (int((sp[0] - 32) * 2), int((sp[1] - 32) * 2)))
lay.block((sp[0] - 34, sp[1] - 34, sp[0] + 34, sp[1] + 34))
B.note(lay, (sp[0] + 30, sp[1]), 'the Shrine of the Hammer', (sp[0] + 230, sp[1] + 40), FT, (30, 26), INK, search=140, seed=5, width=2.2, outside=True)
st = P.T((-80, -18))
B.place_clear(lay, st, 'the still room', FT, (28, 24, 20), INK, search=60)

# ---- tips pass (2026-12-18): the fallen brethren (picture to come) in the margin by the still room
BE.entry(pen, lay, (400, 960), 'haunt', 'OUR FALLEN BRETHREN',
         ['They rise with sword in hand and', 'are swifter than any living man.', 'Flee not, for thou canst not', 'outrun them.',
          'Smite one from behind ere it', 'turneth and one blow sufficeth.', 'Else fire, or the blessed water', 'in plenty.'],
         FT, 25, INK, title_size=31, pic_h=210, pic_w=240, side='top', search=80, seed=111, title_col=RUB)
# the burning shade on the lowest passage, under St. Vale's
FS = ['A burning shade walketh', 'the lowest passage. Water', 'driveth it off, and it', 'leaveth a coal of fire', 'where it fled. It', 'returneth ere long.']
fx, fy, fw, fh = lay.place_lines((1595, 566), FS, FT, 25, INK, search=0)
sx_, sy_ = P.T((-140.4, 27.7))                                    # (the shade's own spot is under the room's name: point below it)
pen.n.arrow((fx - fw / 2 - 12, fy - fh / 2 + 24), (sx_ + 38, sy_ + 46), INK, 2.4, seed=13, bend=-0.12)
# the dead and the ladder, under its own words
B.place_clear(lay, (1590, 1088), 'The risen dead climb no ladder.', FT, (28, 26), INK, search=80)
# St. Tennor's casting floor, inside its footprint
mx, my = P.T((-81, -37.6)); mx, my = mx - 30, my - 90
lay.block(T.molds(pen, (mx, my), 32, INK, seed=115, w=2.8))
for k, t in enumerate(('the casting', 'floor')):                  # (beside it, outside the dashes: the footprint is narrow)
    pen.n.text((mx - 142, my - 12 + k * 30), t, FT, 24, INK)
lay.block((mx - 210, my - 32, mx - 74, my + 36))
# lore/doodle pass (2026-12-18): the first hammer marked under the moulds (black, with its light: the red hammers
# are the ways up), the saint's story in red where the footprint runs over the still room (x 792-966, y 709-864)
lay.block(TD.first_hammer(pen, (mx, my + 62), 11, INK, seed=116, w=1.7))
for k, t in enumerate(('Here Saint', 'Tennor cast the', 'first hammer', 'in a mould.')):
    pen.n.text((879, 744 + k * 25), t, FT, 19, RUB)
lay.block((798, 730, 960, 830))

paper = S.parchment(seed=26)
S.finish(pen, paper, []).save(os.path.join(S.ART, 'out', 'm11_frag.png')); print('ok')
