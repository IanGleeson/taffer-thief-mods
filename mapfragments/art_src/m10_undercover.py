"""the crypt under the Hammerite temple (Undercover), new in pass 3 (2026-12-16). A crib written
for whoever goes in wearing a novice's robe, by a novice who left the order: good laid writing paper (he
took it from the scriptorium) folded in four to carry in a sleeve, iron-gall ink gone brown-black, Gochi
Hand, drawn fast and from memory. He knows the crypt well: every coffin drawn
from its own model in its niche, the two brothers who keep watch, the stairs up and the long passage to
the Inquisitor. His advice down the left; two things you pass on the way down, drawn from life: the
temple gate in ink straight on the sheet across the fold (shot 15), and the foyer window as a
watercolour on a cut piece pasted in (shot 17), and the brothers' banner cut down from shot 18.
Lore/doodle pass (2026-12-18): the brothers' greeting and its answer, with a little hooded novice beside it, in
the bare top right (under the advice there is no room beside the window)."""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'styles'))   # the page kit
import kit as S, frag as G, inkmap as K, icons as I, vignette as V, shotart as SA, helpers_b as B, tips_d as TD
import cv2, numpy as np
from PIL import Image

M = G.Mission(10)
cr = M.select(rooms=r'^Crypts')
P = G.Panel(cr, (720, 250, 1500, 1310), pad=40)
INK = (44, 34, 38)
F, J = 'gochi', 0.9
pen = S.Pen2('scrawl', col=INK, width=3.4)
mc = P.mask(cr, close=2)
pen.walls(mc, seed=10)

# the coffins, each drawn from above from its own model, where it lies
for i, (x, y, z, yaw, nm) in enumerate(M.objects(r'Sarcophagus')):
    sc = V.Scene(10, (x, y, z), 4, walls=False, only='Sarcophagus')
    if not sc.polys: continue
    cover = 2 * 60 * math.tan(math.radians(7))
    v = sc.view((x + 0.01, y, z + 60), (x, y, z), fov=14, size=(200, 200), up=(-1, 0, 0))
    art = V.ink(v, 'line', col=INK, line=2.5, crease=0.8)
    a_ = np.asarray(art).copy(); a_[..., 3] = np.clip(a_[..., 3].astype(np.float32) * 2.2, 0, 255).astype(np.uint8); art = Image.fromarray(a_)
    px = int(cover * P.s)
    c = P.T((x, y))
    pen.c.layer.alpha_composite(art.resize((px * 2, px * 2), Image.LANCZOS), (int((c[0] - px / 2) * 2), int((c[1] - px / 2) * 2)))
from PIL import ImageDraw
pen.c.d = ImageDraw.Draw(pen.c.layer)
lay = S.Layout(pen, plan=mc)
S.levels(pen, P, 10, cr, M, 2, INK, F, 24, lay=lay, max_labels=0)

# the brothers who keep the crypt (hooded figures where they start: 557 stands, 558 walks a patrol)
for (x, y, z, yaw, nm) in M.objects(r'Ham Guard'):
    if z > -60: continue
    c = P.T((x, y))
    I.icon(pen, 'guard', c, 21, INK, 'sketch', seed=int(abs(x)))
    lay.block((c[0] - 26, c[1] - 26, c[0] + 26, c[1] + 26))

# title and his advice
lay.place((420, 200), 'Under the temple', F, 64, INK, jitter=J, seed=1, search=0)
lay.place((420, 262), 'burn this when you know it by heart', F, 30, INK, jitter=J, seed=2, search=0)
# (tips pass 2026-12-18: the broom and "every face" lines were invented and are gone; the two rules that
# really give a false novice away put in their place)
ADV = ['Two brothers keep the crypt.', 'One stands by the first coffins,', 'the other walks the rows.', '',
       'Lift nothing while either of them', 'is looking. They know what lies', 'on every coffin, and they notice', "when it's gone.", '',
       'Carry a blade if you must. Raise', 'it, or put an arrow to the string,', 'where a brother can see, and', 'the robe is no use to you.', '',
       'The coffins of the old priests', 'are in the niches.']
y = 352
for k, ln in enumerate(ADV):
    if ln:
        w_ = S.text_size(ln, F, 30)[0]
        S.hand_text(pen, (150 + w_ / 2, y), ln, F, 30, INK, J, 10 + k); lay.block((146, y - 24, 154 + w_, y + 22))
    y += 39 if ln else 26

# the temple gate, drawn from the street in ink on the sheet itself (the fold goes through it): fourth
# pass, cut out: the arch and the two stone brothers alone, the street under them left out
HAND = ("a quick, confident pen sketch in brown-black iron-gall ink by a young man who copied pictures in a temple "
        "scriptorium: fast loose lines drawn once and left, a little cross-hatching in the shadows, some parts only "
        "suggested, no grey wash")
gate = SA.cut_image(SA.cut_drawing(15, 'gate_exnovice', 'temple gate and the two hooded statues', HAND), INK, width=560,
                    sides={'b': 0.3}, seed=15, shake=1.0)
GX, GY = 1790, 770
pen.n.layer.alpha_composite(gate.resize((gate.width * 2, gate.height * 2), Image.LANCZOS), (int((GX - gate.width / 2) * 2), int((GY - gate.height / 2) * 2)))
lay.block((GX - gate.width / 2 - 10, GY - gate.height / 2 - 10, GX + gate.width / 2 + 10, GY + gate.height / 2 + 10))
lay.place((GX, GY - gate.height / 2 - 34), 'the gate, a stone brother either side', F, 30, INK, jitter=J, seed=40, search=40)

# where it joins the rest of the temple
def way(world, txt, near, seed):
    t = P.T(world)
    B.note(lay, t, txt, near, F, (32, 28), INK, search=120, jitter=J, seed=seed, outside=True)
way((-195, -29), 'up to the sparring room', (P.T((-195, -29))[0] - 60, P.T((-195, -29))[1] - 170), 31)
way((-143, 48), 'up to the storerooms', (P.T((-143, 48))[0] + 230, P.T((-143, 48))[1] + 60), 32)
way((-76, -36), "the Inquisitor's rooms. don't", (P.T((-76, -36))[0] + 300, P.T((-76, -36))[1] - 30), 33)
# the foyer window, in watercolour on a piece of paper cut round the window with scissors and pasted in
def cut_round(art, margin=12, paper_col=(236, 230, 214), seed=0):
    """The drawing on a scrap cut round its own outline in a few straight scissor cuts (opaque)."""
    a = np.asarray(art)[..., 3]
    h, w = a.shape; M_ = margin + 4
    m = np.zeros((h + 2 * M_, w + 2 * M_), np.uint8); m[M_:M_ + h, M_:M_ + w] = (a > 20).astype(np.uint8) * 255
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((25, 25), np.uint8))
    m = cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * margin + 1, 2 * margin + 1)))
    cs, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    c = max(cs, key=cv2.contourArea)
    poly = cv2.approxPolyDP(c, 7, True)
    rng = np.random.default_rng(seed); poly = poly + rng.integers(-2, 3, poly.shape)
    sh = np.zeros_like(m); cv2.fillPoly(sh, [poly.astype(np.int32)], 255)
    base = np.ones(m.shape + (3,), np.float32) * np.array(paper_col, np.float32)
    base *= (0.95 + 0.06 * K.noise(m.shape[0], m.shape[1], 60, seed))[..., None]
    card = Image.fromarray(base.clip(0, 255).astype(np.uint8)).convert('RGBA')
    card.alpha_composite(art, (M_, M_))
    o = np.asarray(card).copy(); o[..., 3] = sh
    return Image.fromarray(o)
win = SA.cut_image(SA.cut_drawing(17, 'window_exnovice', 'stained-glass window', HAND), INK, height=250, seed=17, keep_tone=True)
def faded(art, sat=0.38, warm=(1.0, 0.95, 0.84), alpha=0.82):
    """Cheap watercolours, faded: most of the colour gone out of them, warmed by the paper."""
    o = np.asarray(art).astype(np.float32).copy()
    lum = o[..., :3].mean(2, keepdims=True)
    o[..., :3] = (lum + (o[..., :3] - lum) * sat) * np.array(warm) + np.array([10, 6, 0])
    o[..., 3] *= alpha
    return Image.fromarray(np.clip(o, 0, 255).astype(np.uint8))
win = faded(win)
card = cut_round(win, seed=17)
WX, WY = 390, 1076
B.glue_marks(pen, (WX - 80, WY - 136, WX + 80, WY + 136), seed=3)
cw, ch = B.place_card(pen, card, (WX, WY), angle=3, shadow=True)
lay.block((WX - cw / 2 - 10, WY - ch / 2 - 10, WX + cw / 2 + 10, WY + ch / 2 + 10))
S.hand_text(pen, (WX + 50, WY + ch / 2 + 34), 'the foyer window, inside the gate', F, 29, INK, J, 41)

# the brothers' banner (shot 18, room BarracksRight), drawn alone in ink; his sleeve has rubbed its foot
ban = SA.cut_image(SA.cut_drawing(18, 'banner_exnovice', 'banner with crossed hammers', HAND), INK, height=275,
                   sides={'b': 0.4}, seed=18, shake=1.0)
BX, BY = 1820, 1125
pen.n.layer.alpha_composite(ban.resize((ban.width * 2, ban.height * 2), Image.LANCZOS), (int((BX - ban.width / 2) * 2), int((BY - ban.height / 2) * 2)))
lay.block((BX - ban.width / 2 - 10, BY - ban.height / 2 - 10, BX + ban.width / 2 + 10, BY + ban.height / 2 + 10))
lay.place_lines((BX - 300, BY - 10), ['their banner. it hangs', 'in the barracks'], F, 28, INK, jitter=J, seed=50, search=60)
# lore/doodle pass (2026-12-18): the greeting, with a little hooded novice beside it, in the bare top right
nx_, ny_, nw_, nh_ = lay.place_lines((1840, 300), ['If a brother says', "'Builder walk with thee',", "answer 'And thee.'"], F, 28, INK,
                                     jitter=J, seed=60, search=80, align='l')
# Karras lore (user 2026-12-18): the maker is the apprentice Dolan's steam gyr scalded (canon conversation HM2C1501/1503)
lay.place_lines((1830, 475), ['The burn on my hand is from', "Dolan's steam gyr. Brother Karras", 'offered me a place at his bench', 'after, and I left the Order instead.'], F, 23, INK, jitter=J, seed=71, search=30, align='l')
nv = lay.spot((nx_ - nw_ / 2 - 62, ny_ + 4), 70, 116, search=40)
lay.block(TD.novice(pen, nv, 54, INK, seed=61, w=3.2))
paper = S.laid(seed=13)
S.finish(pen, paper, []).save(os.path.join(S.ART, 'out', 'm10_frag.png')); print('ok')
