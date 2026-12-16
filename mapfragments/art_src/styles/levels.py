"""Where a mission's floors change level: stairs (from the floor geometry), ladders and lifts (from objects).
find(n, polys=None) -> list of dict(kind='stairs'|'ladder'|'lift', pts=[(x, y)] world outline or point,
z=(lo, hi), up=(dx, dy) unit vector pointing uphill (stairs), name).
Stairs: floor polygons a riser apart (0.35-1.8 ft up or down) and next to each other, chained; a chain
that climbs at least 4 ft over at least 4 treads is a flight. polys: limit to these floors (a page's own)."""
import sys, os, re, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import numpy as np
import frag as G


def _cent(p):
    v = np.array([[q[0], q[1]] for q in p['verts']], float)
    return v.mean(0)


def _area(p):
    v = p['verts']
    return abs(sum(v[i][0] * v[(i + 1) % len(v)][1] - v[(i + 1) % len(v)][0] * v[i][1] for i in range(len(v)))) / 2


def _near(a, b, gap=0.6):
    """Do two floor polygons touch or nearly touch (2D)?"""
    ax = [q[0] for q in a['verts']]; ay = [q[1] for q in a['verts']]
    bx = [q[0] for q in b['verts']]; by = [q[1] for q in b['verts']]
    return not (max(ax) + gap < min(bx) or max(bx) + gap < min(ax) or max(ay) + gap < min(by) or max(by) + gap < min(ay))


def stairs(polys):
    small = [p for p in polys if p['medium'] == 1 and 0.3 < _area(p) < 120]
    n = len(small)
    adj = [[] for _ in range(n)]
    cs = [_cent(p) for p in small]
    for i in range(n):
        for j in range(i + 1, n):
            dz = abs(small[i]['z'] - small[j]['z'])
            if 0.35 <= dz <= 1.8 and np.linalg.norm(cs[i] - cs[j]) < 6 and _near(small[i], small[j]):
                adj[i].append(j); adj[j].append(i)
    seen, out = set(), []
    for s in range(n):
        if s in seen or not adj[s]: continue
        comp, st = [], [s]
        seen.add(s)
        while st:
            k = st.pop(); comp.append(k)
            for m in adj[k]:
                if m not in seen: seen.add(m); st.append(m)
        zs = [small[k]['z'] for k in comp]
        levels = len(set(round(z * 2) for z in zs))
        if max(zs) - min(zs) < 4 or levels < 4: continue
        P = np.array([cs[k] for k in comp]); Z = np.array(zs)
        A = np.c_[P - P.mean(0), np.ones(len(P))]
        g = np.linalg.lstsq(A, Z, rcond=None)[0][:2]          # uphill direction
        up = g / (np.linalg.norm(g) + 1e-9)
        pts = [tuple(q[:2]) for k in comp for q in small[k]['verts']]
        out.append(dict(kind='stairs', pts=pts, z=(min(zs), max(zs)), up=tuple(up), n=len(comp),
                        polys=[small[k] for k in comp]))
    return out


def objects(M, kinds=(('lift', r'Platform|MechaLift|hammLift|^Lift|Elevator$'), ('ladder', r'ladder'))):
    out = []
    for kind, rx in kinds:
        for x, y, z, yaw, name in M.objects(rx):
            if kind == 'lift' and re.search(r'Button|amb|TerrPt|Trig| Pt|Relay|vo\d', name, re.I): continue
            if x == 0 and y == 0: continue                    # contained / abstract
            out.append(dict(kind=kind, pts=[(x, y)], z=(z, z), yaw=yaw, name=name))
    return out


def find(n, polys=None, M=None):
    M = M or G.Mission(n)
    polys = polys if polys is not None else M.fp
    return stairs(polys) + objects(M)
