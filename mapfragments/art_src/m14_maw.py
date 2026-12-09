"""Fragment: a route sketch of the Maw (miss14 'Into the Maw of Chaos'), charcoal on darkened paper."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import frag as G
G.BURNT = (22, 17, 12); G.HALO = (70, 55, 40)
import inkmap as K, numpy as np, cv2

M = G.Mission(14)
regions = [('STAIRWAY', r'^Stairway'), ('ICE SLIDES', r'^(IceSlides|BottomOfSlope)'), ('THE CAVERNS', r'^The Maw of'),
           ('TREE LAND', r'^(TreeLand|ByTheTree)'), ('RITUAL PIT', r'^(RitualPit|StartRitual|ByBridge|ByBadPortal)')]
rects = [(80, 200, 760, 760), (780, 200, 1460, 760), (1480, 200, 2140, 760), (240, 800, 1080, 1340), (1120, 800, 1960, 1340)]
paper = G.vanilla_paper(2, 2, bh_thresh=18, grow=31, border=34, kernel=71, flip=True)
paper = np.clip(paper * np.array([0.66, 0.60, 0.52]), 0, 1)
b = G.Burnt()
n = b.notes
INK, RED = (230, 220, 200), (200, 40, 30)
panels = []
for i, ((title, rx), r) in enumerate(zip(regions, rects)):
    ps = M.select(rooms=rx)
    P = G.Panel(ps, (r[0], r[1] + 50, r[2], r[3]), pad=20, trim=1)
    m = P.mask(ps)
    k, lab, st, _ = cv2.connectedComponentsWithStats(cv2.dilate(m, np.ones((15, 15), np.uint8)))
    if k > 2:
        big = st[1:, cv2.CC_STAT_AREA].max()
        keep = [j for j in range(1, k) if st[j, cv2.CC_STAT_AREA] >= 0.25 * big]
        m = (np.isin(lab, keep) & (m > 0)).astype(np.uint8) * 255
    b.plan(m, wall_px=max(6, int(3.0 * P.s)), width=4.5, seed=30 + i * 11)
    n.text(((r[0] + r[2]) / 2, r[1] + 20), title, 'brush', 42, INK)
    panels.append(P)
for i, ln in enumerate(['only what I saw of it.', 'it goes down a long way,', 'and things live down there.']):
    n.text((1030, 1090 + i * 60), ln, 'hand', 40, INK, angle=-2)
G.save(b.compose(paper), 'm14_frag')
print('ok', [round(P.s, 2) for P in panels])
