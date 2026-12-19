"""the crypt under the Hammerite temple (Undercover), new in pass 3 (2026-12-16). A crib written
for whoever goes in wearing a novice's robe, by a novice who left the order: good laid writing paper (he
took it from the scriptorium) folded in four to carry in a sleeve, iron-gall ink gone brown-black, Gochi
Hand, drawn fast and from memory. He knows the crypt well: every coffin drawn
from its own model in its niche, the two brothers who keep watch, the stairs up and the long passage to
the Inquisitor. His advice down the left; two things you pass on the way down, drawn from life: the
temple gate in ink straight on the sheet across the fold (shot 15), and the foyer window as a
watercolour on a cut piece pasted in (shot 17), and the brothers' banner cut down from shot 18.
Lore/doodle pass (2026-12-18): the brothers' greeting and its answer, with a little hooded novice beside it, in
the bare top right (under the advice there is no room beside the window).
Two-pages pass (2026-12-18): this is page B now (found at the foot of the stone brother left of the gate; the
glazier's street-and-gate page, m10_gate.py, is page A, sold). The three pictures show places on page A, so they
went there, redrawn in his pencil: the gate and its stone brothers, the hall window, the barracks banner. In
their place one of the coffins drawn in its niche from the level (bottom left), and the Karras lines moved
down into the bottom right, larger.
Outside-the-temple pass (2026-12-19): page A is now the temple from outside (the glazier's streets, gate and yards).
The room past the Inquisitor's, under the forecourt (TalismanRoom; no map shows it), is on this sheet as a place he
never saw: nothing of it drawn, a rubbed smear and a '?' where it lies, through Panel.mask so 'you are here' lights
it as a soft oval (kit.obscure 'unknown_smudge'). The plan is stretched to reach it (a little smaller than before)
and his line about it sits beside it."""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'styles'))   # the page kit
import kit as S, frag as G, inkmap as K, icons as I, vignette as V, helpers_b as B, tips_d as TD
import cv2, numpy as np
from PIL import Image

M = G.Mission(10)
cr = M.select(rooms=r'^Crypts')
P = G.Panel(cr, (840, 90, 1620, 1400), pad=0, world=(-219, 1, -56, 54))   # down to the room under the forecourt
INK = (44, 34, 38)
F, J = 'gochi', 0.9
pen = S.Pen2('scrawl', col=INK, width=3.4)
mc = P.mask(cr, close=2)
# the room past the Inquisitor's, under the forecourt: never seen, only known of (not drawn; smudged at the end)
unk = cv2.dilate(P.mask(M.select(rooms=r'^(TalismanRoom|MagicTrigger|ScrollTrigger)'), close=5), np.ones((15, 15), np.uint8))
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
uy_, ux_ = np.nonzero(unk); UC = (ux_.mean(), uy_.mean())
lay.block((ux_.min(), uy_.min(), ux_.max(), uy_.max()))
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

# where it joins the rest of the temple
def way(world, txt, near, seed):
    t = P.T(world)
    B.note(lay, t, txt, near, F, (32, 28), INK, search=120, jitter=J, seed=seed, outside=True)
sp = P.T((-195, -29))                                  # (the plan reaches the top of the sheet now: this one goes left of it)
sx_, sy_, sw_, sh_ = lay.place_lines((800, 332), ['up to the', 'sparring room'], F, 30, INK, jitter=J, seed=31, search=10, align='l')
pen.n.arrow((sx_ + sw_ / 2 + 6, sy_ - sh_ / 2 + 12), (sp[0] - 6, sp[1] + 6), INK, 2.6, seed=31, bend=-0.2)
way((-143, 48), 'up to the storerooms', (P.T((-143, 48))[0] + 230, P.T((-143, 48))[1] + 60), 32)
way((-76, -36), "the Inquisitor's rooms. don't", (P.T((-76, -36))[0] + 300, P.T((-76, -36))[1] - 30), 33)
# lore/doodle pass (2026-12-18): the greeting, with a little hooded novice beside it, in the bare top right
nx_, ny_, nw_, nh_ = lay.place_lines((1840, 300), ['If a brother says', "'Builder walk with thee',", "answer 'And thee.'"], F, 28, INK,
                                     jitter=J, seed=60, search=80, align='l')
# Karras lore (user 2026-12-18): the maker is the apprentice Dolan's steam gyr scalded (canon conversation HM2C1501/1503);
# two-pages pass: down in the bottom right where the banner was, larger
lay.place_lines((1840, 1120), ['The burn on my hand is from', "Dolan's steam gyr. Brother Karras", 'offered me a place at his bench', 'after, and I left the Order instead.'], F, 27, INK, jitter=J, seed=71, search=40, align='l')
nv = lay.spot((nx_ - nw_ / 2 - 62, ny_ + 4), 70, 116, search=40)
lay.block(TD.novice(pen, nv, 54, INK, seed=61, w=3.2))
# two-pages pass (2026-12-18): one of the coffins drawn in its niche (from the level), bottom left where the
# window was
sc = V.Scene(10, (-187.2, 43.7, -77.0), 10, walls=True)
v = sc.view((-180.0, 34.0, -71.0), (-187.2, 43.7, -75.5), fov=60, size=(420, 420))
art = V.ink(v, 'hatch', col=INK, line=2.0, fade=0.35, seed=5)
CX, CY = 400, 1080
pen.n.layer.alpha_composite(art.resize((840, 840), Image.LANCZOS), (int((CX - 210) * 2), int((CY - 210) * 2)))
lay.block((CX - 190, CY - 170, CX + 190, CY + 170))
S.hand_text(pen, (CX + 20, CY + 196), 'a coffin in its niche', F, 29, INK, J, 42)
# the room he only knows of: a '?' where it lies, his line beside it
S.rough_text(pen, (UC[0], UC[1] + 6), '?', size=84, col=INK, seed=81, font=F)
lay.place_lines((UC[0] + 300, UC[1] + 10), ['Past the Inquisitor\'s there is a', 'room under the forecourt. Only', 'the High Priest goes in.'], F, 28, INK, jitter=J, seed=82, search=60, align='l')
paper = S.laid(seed=13)
S.finish(pen, paper, [(unk, 'unknown_smudge', 14)]).save(os.path.join(S.ART, 'out', 'm10b_frag.png')); print('ok')
