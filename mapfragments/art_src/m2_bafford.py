"""Fragment: Lord Bafford's cellars (miss2), burnt style, vanilla page 2 paper."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import frag as G
import inkmap as K

M = G.Mission(2)
cel = M.select(rooms=r'^Basement|ActuallyBasement|ConversationTrigger|EnterBasement')
wat = M.select(rooms=r'^Basement|ActuallyBasement|Well Shack', medium=2)
P = G.Panel(cel + wat, (180, 150, 2050, 1330), pad=50)

paper = G.vanilla_paper(2, 2, bh_thresh=18, grow=31, border=34, kernel=71)
b = G.Burnt()
import cv2
mw = P.mask(wat, close=3)
m = cv2.bitwise_or(P.mask(cel), mw)
b.plan(m, wall_px=int(2.4 * P.s), width=6, seed=2)
G.water_hatch(b.core, mw, spacing=22, amp=3, col=G.BURNT, width=2.4, seed=4)

n = b.notes
INK, RED, BR = G.TEXT, K.RED, K.BROWN
n.text((520, 115), 'BAFFORD MANSION', 'brush', 64, INK, angle=-1)
n.text((520, 190), 'CELLARS', 'brush', 64, INK, angle=-1)
n.stroke([(390, 232), (650, 226)], 5, INK, amp=1, seed=3, closed=False)

def pt(x, y): return P.T((x, y))
def note(xy, lines, size=40, col=BR, angle=-2, font='hand'):
    for i, s in enumerate(lines): n.text((xy[0], xy[1] + i * size * 1.25), s, font, size, col, angle=angle)

w = pt(101, 62)
note((w[0] + 260, w[1] + 40), ['UP THE WELL'], 44, INK, 0, 'brush')
n.arrow((w[0] + 140, w[1] + 40), (w[0] + 10, w[1] + 5), INK, 4, seed=5, bend=0.2)
s = pt(-36, 96)
note((s[0] + 250, s[1] - 60), ['STAIRS UP -', 'SERVANTS'], 40, INK, 0, 'brush')
n.arrow((s[0] + 150, s[1] - 40), (s[0] + 15, s[1] - 5), INK, 4, seed=6, bend=-0.2)
c = pt(-24, 24)
n.circle((c[0], c[1] + 40), 70, RED, 5, seed=7); n.text((c[0], c[1] + 40), '?', 'brush', 70, RED)
n.arrow((560, 470), (c[0] - 75, c[1] + 40), BR, 4, seed=8, bend=-0.15)
note((330, 330), ["the old man's counting room?", "saw lamplight through a crack -", "couldn't find the way in.", "door must be upstairs."], 40, BR, -2)
sp = pt(30, -40)
cx, cy = pt(60, -20)
note((330, 900), ['WATER IN THE', 'CELLARS - GOOD', 'PLACE TO DROWN'], 40, INK, 1, 'brush')
note((470, 1150), ['something down here', 'with too many legs!'], 42, RED, -3)
n.arrow((650, 1170), (860, 1150), RED, 4, seed=9, bend=-0.15)
img = G.save(b.compose(paper), 'm2_frag')
print('ok', P.s, 'well', w, 'stairs', s, 'count', c)
