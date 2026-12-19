"""A mini bestiary entry on a map page (tips pass, 2026-12-18): one creature drawn by the page's maker,
with a few lines of how to deal with it in the maker's own voice.

The creature pictures come from in-game shots (user: no creature-mesh reader; shots taken in the game,
asked for first). Until a creature's picture exists, the entry keeps its space and shows a faint pencil
box marked "picture to come" so contact sheets show where it will sit. When the shot is in shots/ and
styled (shotart.cut_drawing), list it in PICS and the drawing replaces the box on the next build.

entry(pen, lay, at, creature, title, lines, ...) -> (x0, y0, x1, y1) of the whole entry."""
import os
from PIL import Image
import kit as S, shotart as SA

# creature -> (shot number in shots/index.json, styled key, subject phrase for cut_drawing). In-game shots of
# 2026-12-19 (the creature frozen and lit, the camera on a marker), drawn in pencil by shotart.cut_drawing with
# the crop kept in the index (fire elemental turned grey, the zombie's stray notebook edge painted out by hand)
PICS = {
    'burrick': (78, 'burrick', 'burrick'),
    'fire elemental': (79, 'fire_elemental', 'fire elemental'),
    'zombie': (80, 'zombie', 'zombie'),
    'haunt': (81, 'haunt', 'haunt'),
    'frogbeast': (82, 'frogbeast_w', 'frog beast'),
    'bugbeast': (83, 'bugbeast', 'bug beast'),
    'crayman': (84, 'crayman', 'crayman'),
}


def picture(creature, ink, height, hand='pencil sketch', seed=0):
    """The creature's drawing as RGBA (page px), or None while the shot doesn't exist yet."""
    if creature not in PICS: return None
    n, key, subject = PICS[creature]
    p = os.path.join(SA.STYLED, '%d_%s.png' % (n, key))
    if not os.path.exists(p):
        try: p = SA.cut_drawing(n, key, subject, hand)
        except Exception: return None
    return SA.cut_image(p, ink, height=height, seed=seed, keep_tone=True, shake=0.6)


def entry(pen, lay, at, creature, title, lines, font, size, col, title_font=None, title_size=None,
          pic_h=190, pic_w=230, side='left', hand='pencil sketch', seed=0, jitter=0.0, search=200, rule=True, title_col=None):
    """Lay the entry out as one block near `at` (page px): the picture on `side` ('left' or 'top'),
    the title, then the lines. Lines are written as given (break them yourself; keep each short).
    title_col: the title's own colour (a rubric), else the lines' colour."""
    tf, ts = title_font or font, title_size or int(size * 1.25)
    tc = title_col or col
    tw, th = S.text_size(title, tf, ts)
    dims = [S.text_size(l, font, size) for l in lines]
    lh = max(d[1] for d in dims) * 1.22 + 4
    txt_w = max([tw] + [d[0] for d in dims]); txt_h = th * 1.3 + lh * len(lines)
    gap = 26
    if side == 'top':
        w, h = max(txt_w, pic_w), pic_h + gap + txt_h
    else:
        w, h = pic_w + gap + txt_w, max(pic_h, txt_h)
    cx, cy = lay.spot(at, w, h, search, outside=True)
    x0, y0 = cx - w / 2, cy - h / 2
    if side == 'top':
        pc = (cx, y0 + pic_h / 2); tx0, ty0 = cx - txt_w / 2, y0 + pic_h + gap
    else:
        pc = (x0 + pic_w / 2, cy); tx0, ty0 = x0 + pic_w + gap, cy - txt_h / 2
    art = picture(creature, col, pic_h, hand, seed)
    if art is not None:
        if art.width > pic_w: art = art.resize((pic_w, int(art.height * pic_w / art.width)), Image.LANCZOS)
        ss = pen.n.ss
        a = art.resize((art.width * ss, art.height * ss), Image.LANCZOS)
        pen.n.layer.alpha_composite(a, (int(pc[0] * ss - a.width / 2), int(pc[1] * ss - a.height / 2)))
    else:                                    # placeholder: faint pencil box, clearly not final
        bx = (pc[0] - pic_w / 2 + 6, pc[1] - pic_h / 2 + 6, pc[0] + pic_w / 2 - 6, pc[1] + pic_h / 2 - 6)
        grey = (150, 150, 150)
        pen.n.stroke([(bx[0], bx[1]), (bx[2], bx[1]), (bx[2], bx[3]), (bx[0], bx[3])], 1.6, grey, amp=0.3, seed=seed + 7)
        pen.n.text(pc, '%s picture' % creature, 'hand', 22, grey)
    # title, then the lines, left-aligned under it
    if jitter: S.hand_text(pen, (tx0 + tw / 2, ty0 + th / 2), title, tf, ts, tc, jitter, seed)
    else: pen.n.text((tx0 + tw / 2, ty0 + th / 2), title, tf, ts, tc)
    if rule:
        pen.n.stroke([(tx0, ty0 + th + 6), (tx0 + tw, ty0 + th + 5)], 2.0, tc, amp=0.3, seed=seed + 3, closed=False)
    y = ty0 + th * 1.3 + lh / 2
    for i, (ln, d) in enumerate(zip(lines, dims)):
        x = tx0 + d[0] / 2
        if jitter: S.hand_text(pen, (x, y), ln, font, size, col, jitter, seed + 11 + i)
        else: pen.n.text((x, y), ln, font, size, col)
        y += lh
    box = (x0 - 6, y0 - 6, x0 + w + 6, y0 + h + 6)
    lay.block(box)
    return box
