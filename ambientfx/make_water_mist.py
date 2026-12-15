"""Find the water surfaces of the original missions and write where the mist goes.

Reads each mission's compiled world (WREXT): a water surface is a flat opening
(portal) between a water cell and an air cell. Points on a SPACING ft grid that
fall inside a surface become mist emitters; a surface too small to hold a grid
point gets one at its centre if it is at least MIN_AREA sq ft. Points sit
LIFT ft above the water.

The Maw of Chaos has far more water than any other mission (549 points at
10 ft), so its grid is wider (SPACING_FOR): about 300 points, near the Lost
City's count. The script widens each emitter's box to match (TPAmbWaterSpacing),
so the mist covers the same water, a little thinner.

Missions come from tfroutes.kpf (the rebuilt missions the game loads with
Climbing Routes), else t1fixed.kpf. The water is the same in both.

Writes sq_scripts/tp_ambientfx_water.nut:
    ::TPAmbWater <- { [map number] = [[x, y, z, outdoors 0/1], ...], ... }
    ::TPAmbWaterSpacing <- { [map number] = feet, ... }   (maps not at SPACING)

usage: python -I make_water_mist.py
"""
import collections
import math
import os
import sys
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
GAME = os.path.normpath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, os.path.join(GAME, '_dromed', 'tools'))
import gamesys  # noqa: E402
import wr       # noqa: E402

MAPS = [1, 2, 3, 4, 5, 6, 7, 9, 10, 11, 12, 13, 14, 15, 16, 17]
SPACING = 10.0     # feet between mist emitters
SPACING_FOR = {14: 14.0}   # map number -> a wider grid (the Maw: 549 points at 10 ft, 295 at 14)
MIN_AREA = 12.0    # sq ft: smaller pools get no mist
LIFT = 0.25        # feet above the water


def mission(m):
    for kpf in ('tfroutes.kpf', 't1fixed.kpf'):
        z = zipfile.ZipFile(os.path.join(GAME, 'mods', kpf))
        for x in z.namelist():
            if x.lower() == 'miss%d.mis' % m:
                return z.read(x)
    raise SystemExit('miss%d.mis not found' % m)


def inside(px, py, vs):
    """Point in a convex polygon (xy), either winding."""
    sign = 0
    for i in range(len(vs)):
        x1, y1 = vs[i][0], vs[i][1]
        x2, y2 = vs[(i + 1) % len(vs)][0], vs[(i + 1) % len(vs)][1]
        c = (x2 - x1) * (py - y1) - (y2 - y1) * (px - x1)
        if abs(c) < 1e-6:
            continue
        s = 1 if c > 0 else -1
        if sign == 0:
            sign = s
        elif s != sign:
            return False
    return True


def area(vs):
    a = 0.0
    for i in range(len(vs)):
        x1, y1 = vs[i][0], vs[i][1]
        x2, y2 = vs[(i + 1) % len(vs)][0], vs[(i + 1) % len(vs)][1]
        a += x1 * y2 - x2 * y1
    return abs(a) / 2


def contains(cell, x, y, z, eps=0.01):
    """Is the point inside the convex cell? (Plane sign taken from the cell's centre.)"""
    cx, cy, cz = cell['center']
    for p in cell['polys']:
        pl = p['plane']
        if not pl:
            continue
        a, b, c, d = pl
        sc = a * cx + b * cy + c * cz + d
        sp = a * x + b * y + c * z + d
        if sc > 0 and sp < -eps or sc < 0 and sp > eps:
            return False
    return True


def open_sky(cells, ci, x, y, z, up=200.0):
    """March straight up from (x, y, z) in cell ci: True if it reaches a cell with sky
    before hitting a solid roof."""
    h = z
    while h < z + up:
        h += 1.0
        if contains(cells[ci], x, y, h):
            continue
        nxt = None
        for p in cells[ci]['polys']:
            if p['portal'] and p['dest'] < len(cells) and contains(cells[p['dest']], x, y, h):
                nxt = p['dest']
                break
        if nxt is None:
            return cells[ci]['sky']
        ci = nxt
    return True


def surfaces(m):
    C = gamesys.chunks(mission(m))
    cells, _, _ = wr.parse(b'\0' * 24 + C['WREXT'])
    out = []
    for c in cells:
        if c['medium'] != 2:
            continue
        for p in c['polys']:
            if not p['portal'] or p['dest'] >= len(cells):
                continue
            air = cells[p['dest']]
            if air['medium'] != 1 or not p['plane'] or abs(p['plane'][2]) < 0.95:
                continue
            vs = p['verts']
            z = sum(v[2] for v in vs) / len(vs)
            cx, cy = sum(v[0] for v in vs) / len(vs), sum(v[1] for v in vs) / len(vs)
            out.append(dict(verts=vs, z=z, area=area(vs), sky=open_sky(cells, p['dest'], cx, cy, z + 0.5)))
    return out


def points(m):
    sp = SPACING_FOR.get(m, SPACING)
    pts = {}
    for s in surfaces(m):
        vs = s['verts']
        xs, ys = [v[0] for v in vs], [v[1] for v in vs]
        got = False
        for gx in range(int(math.floor(min(xs) / sp)), int(math.ceil(max(xs) / sp)) + 1):
            for gy in range(int(math.floor(min(ys) / sp)), int(math.ceil(max(ys) / sp)) + 1):
                x, y = gx * sp, gy * sp
                if inside(x, y, vs):
                    key = (gx, gy, round(s['z']))
                    pts[key] = (x, y, s['z'] + LIFT, 1 if s['sky'] else 0)
                    got = True
        if not got and s['area'] >= MIN_AREA:
            cx, cy = sum(xs) / len(xs), sum(ys) / len(ys)
            near = any(abs(p[0] - cx) < sp * 0.7 and abs(p[1] - cy) < sp * 0.7 and abs(p[2] - s['z'] - LIFT) < 1
                       for p in pts.values())
            if not near:
                pts[('c', round(cx), round(cy), round(s['z']))] = (cx, cy, s['z'] + LIFT, 1 if s['sky'] else 0)
    return sorted(pts.values())


def main():
    lines = ['// Generated by make_water_mist.py - where the mist goes over water, per map number.',
             '// [x, y, z, outdoors (1) or under a roof (0)]',
             '::TPAmbWater <- {']
    for m in MAPS:
        ps = points(m)
        out = sum(p[3] for p in ps)
        print('miss%-2d %4d points (%d outdoors)' % (m, len(ps), out))
        body = ', '.join('[%.1f,%.1f,%.2f,%d]' % p for p in ps)
        lines.append('    [%d] = [%s],' % (m, body))
    lines.append('}')
    lines.append('// feet between the points, where not %g (the emitters\' boxes are made this wide)' % SPACING)
    lines.append('::TPAmbWaterSpacing <- {%s}' % ', '.join('[%d] = %.1f' % (m, s) for m, s in sorted(SPACING_FOR.items())))
    path = os.path.join(HERE, 'sq_scripts', 'tp_ambientfx_water.nut')
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', newline='\n') as f:
        f.write('\n'.join(lines) + '\n')
    print('wrote', path)


if __name__ == '__main__':
    main()
