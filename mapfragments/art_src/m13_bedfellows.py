"""the west streets and the temple graveyard (Strange Bedfellows), set down
by a Hammerite novice who got out over the graveyard while the beasts took the temple. He was a
scriptorium hand: the heading in careful temple capitals, then the rest in a hurried quill on a sheet
of ruled temple parchment. He knows the graveyard stone by stone and the streets only as far as he ran;
the temple itself he leaves as a black block (it is theirs now), with the beasts marked where he saw
them. Two drawings: the graveyard wall, framed as a scribe frames a picture, and the bones in the
kitchen, done fast. The sheet was folded in four to carry; his cut hand left blood on one corner.
Two-pages pass (2026-12-18): this is page A (sold). The tip about the great chapel's open altar went to page B
(m13b_chapel.py, the vigil novice's leaf of the great chapel and the way down, found outside the graveyard gate):
B draws the chapel. The hall-tiles tip moved left into its place."""
import sys, os, re
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'styles'))   # the page kit
import kit as S, frag as G, shotart as SA, helpers_c as C, vignette as V, tips_c as TC, bestiary as B
import cv2, numpy as np
from PIL import Image

M = G.Mission(13)
st = M.select(rooms=r'^(WestStreets|NearBody)')
gy = M.select(rooms=r'^Graveyard')
TEMPLE = r'LowerFloor|UpperFloor|MainChurch|Foyer|FrontGate'
tp = [p for p in M.select(rooms=TEMPLE, exclude=r'^(Graveyard|TalismanRoom)') if p['z'] > -50]
P = G.Panel(st + gy, (330, 400, 1600, 1250), pad=20, rot=270)
INK, RED = (52, 34, 22), (138, 30, 20)
pen = S.Pen2('scratch', col=INK, width=3.4)
ms = P.mask(st, close=7); mg = P.mask(gy, close=7)
n_, lab, stt, _ = cv2.connectedComponentsWithStats(ms)          # (a stray scrap of street off by itself: not drawn)
ms = (np.isin(lab, [j for j in range(1, n_) if stt[j, cv2.CC_STAT_AREA] > 0.05 * stt[1:, cv2.CC_STAT_AREA].max()]) * 255).astype(np.uint8)
mt = cv2.morphologyEx(P.mask(tp, close=9, clip=False), cv2.MORPH_CLOSE, np.ones((41, 41), np.uint8))
TOPC = 385                                       # he drew the temple only as far up the sheet as this (tips pass: 330 -> 385, room for two notes above it)
edge = np.zeros_like(mt); cv2.rectangle(edge, (175, TOPC), (1700, G.H - 165), 255, -1)
mt = cv2.bitwise_and(mt, edge)
mt = cv2.bitwise_and(mt, cv2.bitwise_not(cv2.dilate(mg | ms, np.ones((5, 5), np.uint8))))
# the temple: its outline, filled with close hatching (not his to walk any more)
yy, xx = np.mgrid[0:G.H, 0:G.W]
hat = ((((xx + yy) % 11) < 2) & (mt > 0)).astype(np.uint8) * 255
S.fill_mask(pen, hat, INK, 150)
pen.walls(mt, seed=3)
pen.walls(ms, seed=5)
pen.walls(mg, seed=7)
plan = ms | mg | mt
lay = S.Layout(pen, plan=plan); J = 1.1
HF, HT = 'gochi', 'marcellus'
far = np.zeros_like(mt); far[TOPC - 40:TOPC + 70, 175:1700] = 255      # where his drawing of it gives out

# ---- heading, in the strip above the temple
lay.place((640, 200), 'THE WEST WAY INTO THE TEMPLE', HT, 52, INK, search=20, outside=True)
lay.place_lines((1660, 207), ['the beasts have our house. they came up out of the', 'ground and carried the brothers down below'], HF, 28, RED, jitter=J, seed=2, search=30, outside=True)

# ---- the graveyard: its name under it, the drawing of its wall, the lever
gx = [P.T((-180, -66))[0], P.T((-113, -66))[0]]; gyb = mg.nonzero()[0].max()
lay.place(((gx[0] + gx[1]) / 2 - 50, gyb + 42), 'OUR GRAVEYARD', HT, 36, INK, search=30, outside=True)
idx = {e['n']: e for e in SA.index()}
# fourth pass (2026-12-16): (i) the wall drawn in a roundel, as a scribe rounds a picture, the rose window
# and the lamp inside it; (ii) only the bones on the hearth, done fast with no frame
HAND = ("a quick quill drawing in brown ink by a temple copyist in a hurry: practised but rushed lines, a little "
        "hatching, a few loose flourishes, no grey wash")
def put(art, c):
    pen.n.layer.alpha_composite(art.resize((art.width * 2, art.height * 2), Image.LANCZOS), (int((c[0] - art.width / 2) * 2), int((c[1] - art.height / 2) * 2)))
e26, e28 = idx[26], idx[28]
R1 = 150
A1 = (420, gyb + 250)
wall = SA.cut_image(SA.cut_drawing(26, 'rosewin_novice', 'rose window, lamp and gravestone', HAND), INK, width=560, seed=26, shake=1.0)
wa = np.asarray(wall).copy(); hh_, ww_ = wa.shape[:2]
cx_, cy_ = int(ww_ * 0.46), int(hh_ * 0.44)
yy_, xx_ = np.mgrid[0:hh_, 0:ww_]
ring_ = np.clip((R1 - 4 - np.hypot(xx_ - cx_, yy_ - cy_)) / 3, 0, 1)
wa[..., 3] = (wa[..., 3] * ring_).astype(np.uint8)
wa = wa[max(0, cy_ - R1):cy_ + R1, max(0, cx_ - R1):cx_ + R1]
put(Image.fromarray(wa), A1)
for r_, w_ in ((R1, 2.6), (R1 + 9, 1.6)):                       # the scribe's two ruled circles
    pts = [(A1[0] + r_ * np.cos(t), A1[1] + r_ * np.sin(t)) for t in np.linspace(-0.3, 2 * np.pi - 0.2, 60)]
    pen.n.stroke(pts, w_, INK, amp=0.3, seed=int(r_), closed=False)
for t in (0.25 * np.pi, 0.75 * np.pi, 1.25 * np.pi, 1.75 * np.pi):  # small flourishes where a scribe ties them off
    q = (A1[0] + (R1 + 18) * np.cos(t), A1[1] + (R1 + 18) * np.sin(t))
    pen.n.stroke([(q[0] - 8 * np.sin(t), q[1] + 8 * np.cos(t)), q, (q[0] + 8 * np.sin(t), q[1] - 8 * np.cos(t))], 1.8, INK, amp=0.6, seed=int(t * 10), closed=False)
lay.block((A1[0] - R1 - 26, A1[1] - R1 - 26, A1[0] + R1 + 26, A1[1] + R1 + 26))
bones = SA.cut_image(SA.cut_drawing(28, 'bones_novice', 'bones on the hearth', HAND), INK, width=410, sides={'l': 0.2}, seed=28, shake=1.4)
A2 = (1855, 612)
put(bones, A2); lay.block((A2[0] - bones.width / 2 - 10, A2[1] - bones.height / 2 - 10, A2[0] + bones.width / 2 + 10, A2[1] + bones.height / 2 + 10))
for e, num in ((e26, 'i.'), (e28, 'ii.')):
    x, y = SA.sight_mark(pen, P, e, INK, length=40, spread=24, seed=e['n'])
    lay.block((x - 12, y - 12, x + 12, y + 12))
    lay.place((x + 20, y - 22), num, HF, 30, INK, search=40)
lay.place_lines((A1[0] + R1 + 150, A1[1] + 70), ['i.  the wall of our', 'graveyard, with the', 'rose window above it'], HF, 27, INK, jitter=J, seed=21, search=60, outside=True, align='l')
lay.place_lines((A2[0], A2[1] + bones.height / 2 + 56), ['ii.  what they left of', 'Brother Cook, in the kitchen'], HF, 30, INK, jitter=J, seed=22, search=40, outside=True)
pq = P.T((-147, -76.2))
nx, ny, nw, nh = lay.place_lines((790, gyb + 190), ['the brothers\u2019', 'plaques. we', 'polished them', 'every week'], HF, 30, INK, jitter=J, seed=61, search=40, outside=True)
pen.n.arrow((nx, ny - nh / 2 - 8), (pq[0] + 40, pq[1] + 22), INK, 2.2, seed=61, bend=0.2)

# ---- the graveyard, stone by stone
for i, (x, y, z, yaw, nm) in enumerate(M.objects(r'gravestone')):
    t = P.T((x, y)); C.draw_gravestone(pen, t, 12, INK, seed=30 + i, w=2.2); lay.block((t[0] - 12, t[1] - 14, t[0] + 12, t[1] + 12))
sc = V.Scene(13, (-147.0, -52.0, -42.0), 6, walls=False, only=r'HammerStatue')
iv = sc.view((-159, -60, -40), (-147.0, -52.0, -38.0), fov=45, size=(200, 200))
hs = V.icon_image(iv, 'hatch', 70, col=INK, seed=3)
t = P.T((-147.0, -52.0)); C.paste(pen, hs, (t[0], t[1] - 18), (70, 70)); lay.block((t[0] - 26, t[1] - 54, t[0] + 26, t[1] + 16))
for k, (x, y, z, yaw, nm) in enumerate(M.objects(r'GoldPlaque')):
    q = P.T((x, y))
    pen.n.stroke([(q[0] - 9, q[1] - 5), (q[0] + 9, q[1] - 5), (q[0] + 9, q[1] + 5), (q[0] - 9, q[1] + 5)], 2, INK, amp=0.2, seed=50 + k, closed=True)
    lay.block((q[0] - 11, q[1] - 7, q[0] + 11, q[1] + 7))
def at(world, lines, col=INK, size=30, prefer=None, seed=0, stop=0, own=None, font=HF):
    return C.label_near(lay, pen, P.T(world), lines, font, size, col, own=own, reach=260, jitter=J, seed=seed, prefer=prefer, width=2, stop=stop)
gate = P.T((-113, -67)); S.small_cross(pen, gate, RED, 9)

# ---- the temple: theirs now; the beasts where he saw them
def beasts(pat, draw, gap=40):
    keep = []
    for (x, y, z, yaw, nm) in M.objects(pat):
        t = P.T((x, y))
        if not (0 <= int(t[1]) < G.H and 0 <= int(t[0]) < G.W) or not plan[int(t[1]), int(t[0])]: continue
        if all(np.hypot(t[0] - k[0], t[1] - k[1]) > gap for k in keep): keep.append(t)
    for i, t in enumerate(keep):
        x, y = lay.spot(t, 34, 34, search=24)
        if not plan[int(y), int(x)]: x, y = t
        draw(pen, (x, y), 15, RED, seed=80 + i)
        lay.block((x - 17, y - 17, x + 17, y + 17))
    return keep
beasts(r'ApeBeast', lambda p, c, s, col, seed: C.draw_ape(p, c, s, col, seed=seed, w=2.4))
beasts(r'FrogBeast', lambda p, c, s, col, seed: C.draw_frog(p, c, s, col, seed=seed, w=2.4))
beasts(r'BugBeast', lambda p, c, s, col, seed: TC.draw_bugbeast(p, c, s, col, seed=seed, w=2.4))

# ---- the street, as far as he ran
for i, (x, y) in enumerate(((-46.4, -68.0), (-91.8, -52.7), (13.5, -106.5), (-156.2, -52.5))):
    t = P.T((x, y)); q = lay.spot(t, 26, 40, search=24); C.draw_lamp(pen, q, 20, INK, seed=90 + i, w=2.6); lay.block((q[0] - 16, q[1] - 24, q[0] + 16, q[1] + 22))
ys_, xs_ = np.nonzero(ms[:, 1380:1560]); wx = 1380 + np.median(xs_)
lay.place((wx, 840), 'WEST STREET', HT, 34, INK, angle=90, search=60)
def note(xy, lines, target=None, col=INK, seed=0, stop=10, size=30):
    return C.write_note(lay, pen, xy, lines, HF, size, col, jitter=J, seed=seed, target=None if target is None else P.T(target), stop=stop)
gx_, gy_ = P.T((-113, -67))                     # his mark: written on the passage floor beside the graveyard
S.hand_text(pen, (915, 803), 'I got out here', HF, 26, RED, J, 63); lay.block((815, 780, 1015, 826))
pen.n.stroke([(812, 806), (gx_ + 22, gy_ + 4)], 2.0, RED, amp=0.4, seed=63, closed=False)
gx_g, gy_g, gw_g, gh_g = lay.place_lines((1185, 625), ['the great gate.', 'a bowman lies', 'dead in it'], HF, 24, INK, spacing=1.15, jitter=J, seed=72, search=60, outside=True)
gt = P.T((-41, 0))                                # the gate, in the temple's east wall: the line comes to it from outside
pen.n.stroke([(gx_g + gw_g / 2 - 30, gy_g - gh_g / 2 - 4), (gt[0] + 70, gt[1] + 40), (gt[0] + 54, gt[1] + 6)], 2.0, INK, amp=0.4, seed=72, closed=False)
note((1760, 880), ['one of the Watch,', 'dead by the wall'], (32.0, -34.0), INK, 74, 10)
note((1800, 1060), ['the red marks are', 'beasts. keep out', 'of the lamplight'], None, INK, 76)
note((1690, 1230), ['I do not know the', 'streets past here'], (40, -140), INK, 75, 10)


# ---- tips pass (2026-12-18): the bug-woman, and three things a brother would tell a friend of the house (two-pages
# pass: the open altar went to page B)
def tip(xy, lines, seed, size=24, search=80):
    return lay.place_lines(xy, lines, HF, size, INK, spacing=1.15, jitter=J, seed=seed, search=search, outside=True)
B.entry(pen, lay, (1612, 380), 'bugbeast', 'THE BUG-WOMAN.',
        ['Slow afoot, yet she sendeth her swarm from', 'afar. The sleeping fumes lay her down, but',
         'only the blade endeth her. Meddle not with', 'one, lest thou have to do with all of them.'],
        HF, 24, INK, title_font=HT, title_size=30, pic_w=210, pic_h=200, side='left', seed=131, jitter=J, search=60)
tip((620, 308), ['The tiles of the hall ring', 'under a boot. Tread upon', 'the banner that is fallen.'], 133, search=40)
tip((1345, 1200), ['If thou art come to help', 'us, the brothers that live', 'will not raise a hammer', 'against thee.'], 134, search=40)

paper = C.scriptorium(seed=16)
img = S.finish(pen, paper, [(far, 'fade', 9)])

def blood_marks(img, seed=0):
    """His cut hand on the corner, dried: a translucent patch where the hand pressed, thicker where it
    pooled, with a few dark clots; fine streaks pulled out along the wipe, feathering into gaps as the blood
    ran out; many drops, crisp, a few that ran, with tiny specks round them. Dark brown-red, darker at the
    dried rim, over the ink too."""
    rng = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:G.H, 0:G.W].astype(np.float32)
    th = np.zeros((G.H, G.W), np.float32)                   # how thick the blood lies, 0..1
    def nz(sc, k): return S.K.noise(G.H, G.W, sc, seed + k)
    ang = np.radians(118); ca, sa = np.cos(ang), np.sin(ang)
    ox, oy = 1965, 1135
    u = (xx - ox) * ca + (yy - oy) * sa; v = -(xx - ox) * sa + (yy - oy) * ca
    L = 360
    # where the hand pressed: a translucent patch, thicker where it pooled, a few dark clots
    pr = np.hypot((u + 15) / 85, v / 105) + (nz(16, 5) - 0.5) * 0.55 + (nz(5, 7) - 0.5) * 0.12
    patch = np.clip((1 - pr) / 0.06, 0, 1)
    pool = np.clip((nz(40, 6) - 0.35) * 1.6, 0, 1)
    th = np.maximum(th, patch * (0.3 + 0.5 * pool + 0.15 * nz(3, 8)))
    for k in range(6):                                        # clots
        cx_, cy_ = ox + rng.normal(0, 45), oy + rng.normal(-10, 40)
        d = np.hypot(xx - cx_, yy - cy_) / rng.uniform(4, 9)
        th = np.maximum(th, np.clip((1 - d) / 0.3, 0, 1) * 0.95 * patch)
    # the drag: fine streaks pulled out along the wipe, feathering into gaps as the blood ran out
    grain = rng.random((G.H, G.W)).astype(np.float32)
    grain = cv2.GaussianBlur(grain, (0, 0), 1.6)
    kl = 81; kern = np.zeros((kl, kl), np.float32)
    c0 = kl // 2; dx_, dy_ = ca * c0, sa * c0
    cv2.line(kern, (int(c0 - dx_), int(c0 - dy_)), (int(c0 + dx_), int(c0 + dy_)), 1, 1); kern /= kern.sum()
    streaks = cv2.filter2D(grain, -1, kern)
    streaks = (streaks - streaks.mean()) / (streaks.std() + 1e-6)          # ~N(0,1), long along the wipe
    along = np.clip(u / L, 0, 1)
    half = (115 - 55 * along) * (0.85 + 0.3 * nz(40, 11))                  # the hand's width, narrowing as it lifts
    env = np.clip((half - np.abs(v - np.sin(u / 110) * 12)) / 25, 0, 1) * np.clip((u + 60 + (nz(30, 13) - 0.5) * 90) / 70, 0, 1)   # grows out of the patch, no start line
    env *= np.clip((L * (0.9 + 0.3 * nz(60, 12)) - u) / 120, 0, 1)        # runs out, unevenly
    thr = -0.6 + 2.0 * along                                                # more and more of it misses the paper
    drag = np.clip((streaks - thr) / 0.9, 0, 1) * env * (0.85 - 0.45 * along)
    th = np.maximum(th, drag)
    # drops: crisp, some big; the big ones ran a little; tiny satellite specks
    for k in range(30):
        x, y = rng.uniform(1660, 2110), rng.uniform(960, 1350)
        rad = rng.uniform(4, 16)
        d = np.hypot(xx - x, yy - y) / (rad * (1 + (nz(3, 60 + k) - 0.5) * 0.3))
        th = np.maximum(th, np.clip((1 - d) / 0.12, 0, 1) * 0.95)
        if rad > 13 and rng.random() < 0.5:                  # now and then a big one ran a little: short, tapering to nothing
            run = rng.uniform(14, 30); t = np.clip((yy - y) / run, 0, 1)
            tail = (yy > y) & (yy < y + run) & (np.abs(xx - x - (yy - y) * 0.1) < rad * 0.4 * (1 - t))
            th = np.maximum(th, tail * 0.6 * (1 - 0.5 * t))
        for _ in range(int(rad / 2.5)):
            sx, sy = x + rng.normal(0, rad * 2.4), y + rng.normal(0, rad * 2.4)
            th = np.maximum(th, (np.hypot(xx - sx, yy - sy) < rng.uniform(1, 2.8)) * 0.85)
    m = (th > 0.05).astype(np.uint8)
    rim = (m - cv2.erode(m, np.ones((5, 5), np.uint8))).astype(np.float32)        # dried darker at its edge
    rim = cv2.GaussianBlur(rim, (0, 0), 1.0)
    th = np.clip(cv2.GaussianBlur(th, (0, 0), 0.8) * (0.8 + 0.3 * nz(4, 70)) + rim * 0.45, 0, 1)
    soak = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 3) * 0.12 * (1 - m)      # a faint halo where the paper drank it
    f = np.asarray(img.convert('RGB')).astype(np.float32) / 255
    body = np.array([0.50, 0.15, 0.10], np.float32); dark = np.array([0.30, 0.08, 0.05], np.float32)
    col = body * (1 - th[..., None]) + dark * th[..., None]
    a = np.clip(0.25 + th * 0.85, 0, 1) * m + soak
    f = f * (1 - a[..., None] * (1 - col))
    return S.Image.fromarray(np.clip(f * 255, 0, 255).astype(np.uint8))
img = blood_marks(img, seed=5)
img = C.crease(img, (1104, -50), (1110, G.H + 50), 1.0, seed=1, paper=paper)
img = C.crease(img, (-50, 724), (G.W + 50, 716), 0.8, seed=2, paper=paper)
img.save(os.path.join(S.ART, 'out', 'm13_frag.png')); print('ok', P.s)
