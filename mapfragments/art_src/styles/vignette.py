"""Little drawings of real places and things, made from the level itself: a view rendered from a camera
standing in the level (its walls from the world rep, its objects from their own models), then turned
into ink: the edges where one surface meets another, and hatching where the light doesn't reach.
No game needed. Used for landmark pictures and 'seen from here' sketches on the map pages.

  sc = Scene(n, center, radius)                 # world polygons (and objects) within radius ft
  img = sc.view(eye, target, fov=60, size=(900, 600))   # -> dict of buffers
  art = ink(img, style='line'|'hatch'|'wash', col=..)   # -> RGBA PIL image, transparent paper
"""
import sys, os, math, struct, io, re, zipfile, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
ART = os.path.dirname(HERE)
ROOT = os.path.dirname(os.path.dirname(ART))
sys.path.insert(0, ART); sys.path.insert(0, os.path.join(ROOT, 'tools'))
import numpy as np, cv2
from PIL import Image
import frag as G  # puts sec/ (mbscan_lib, rooms, wr) on the path
import floors as F, mbscan_lib as L
import darkbin

GAME = os.path.dirname(ROOT)
ARCHIVES = [os.path.join(GAME, 'mods', 'thiefee.kpf'), os.path.join(GAME, 'mods', 't1fixed.kpf'),
            os.path.join(GAME, 'thief.kpf'), os.path.join(GAME, 'base.kpf')]
_zips, _models = {}, {}


def _archive_read(rel):
    for a in ARCHIVES:
        if not os.path.exists(a): continue
        z = _zips.get(a) or _zips.setdefault(a, zipfile.ZipFile(a))
        if not hasattr(z, '_lower'): z._lower = {n.lower(): n for n in z.namelist()}
        n = z._lower.get(rel.lower())
        if n: return z.read(n)
    return None


def model_polys(name):
    """[(N x 3 verts)] of a model in its own space, or [] if it can't be read."""
    if name in _models: return _models[name]
    data = _archive_read('obj/%s.bin' % name)
    out = []
    if data:
        with tempfile.NamedTemporaryFile(suffix='.bin', delete=False) as f: f.write(data); tmp = f.name
        try:
            m = darkbin.read(tmp); vs = np.array(darkbin.world_verts(m), np.float64)
            out = [vs[list(p['verts'])] for p in m.pgons if len(p['verts']) >= 3 and max(p['verts']) < len(vs)]
        except Exception:
            out = []
        finally:
            os.unlink(tmp)
    _models[name] = out
    return out


def _rot(bh):
    """Dark facing (bank, pitch, heading as 0..65535) -> 3x3 matrix."""
    b, p, h = [v * 2 * math.pi / 65536 for v in bh]
    cb, sb, cp, sp, ch, sh = math.cos(b), math.sin(b), math.cos(p), math.sin(p), math.cos(h), math.sin(h)
    Rz = np.array([[ch, -sh, 0], [sh, ch, 0], [0, 0, 1]]); Ry = np.array([[cp, 0, sp], [0, 1, 0], [-sp, 0, cp]])
    Rx = np.array([[1, 0, 0], [0, cb, -sb], [0, sb, cb]])
    return Rz @ Ry @ Rx


class Scene:
    def __init__(self, n, center, radius, objects=True, skip=r'FX_|particle|Marker|Room|Trap|Relay|amb |Flow Group|Light|Sound',
                 target=None, walls=True, only=None, box=None):
        """only: object name/archetype regex - keep just those objects (a landmark's own model).
        box: (x0, x1, y0, y1, z0, z1) - walls wholly inside it are tagged as the target (a building)."""
        """target: room-name regex; walls of cells in those rooms are tagged, for find_eye()."""
        cells, rooms, names, _, _ = F.load(n)
        c = np.array(center, float)
        self.n = n
        self.polys = []                     # (verts Nx3, normal, d, kind 0 wall / 1 object / 2 target wall, tex)
        for cl in cells:
            if np.linalg.norm(np.array(cl['center']) - c) > radius + cl['radius']: continue
            tg = False
            if target:
                rm = F.room_at(rooms, cl['center'])
                tg = bool(rm and re.search(target, names.get(rm['oid'], '') or ''))
            if not walls: break
            for p in cl['polys']:
                if p['portal'] or not p['plane'] or len(p['verts']) < 3: continue
                v = np.array(p['verts'], float)
                if np.min(np.linalg.norm(v - c, axis=1)) > radius: continue
                nx, ny, nz, d = p['plane']
                if box is not None:
                    tg = bool(np.all((v[:, 0] >= box[0]) & (v[:, 0] <= box[1]) & (v[:, 1] >= box[2]) & (v[:, 1] <= box[3]) & (v[:, 2] >= box[4]) & (v[:, 2] <= box[5])))
                    tg = tg and nz > -0.7           # (not the cave roof above it)
                self.polys.append((v, np.array([nx, ny, nz]), d, 2 if tg else 0, p['tex']))
        if objects:
            _, names, models, par, pos, scale = L.mission(n)
            for o, (x, y, z, bh) in pos.items():
                if o <= 0 or np.linalg.norm(np.array([x, y, z]) - c) > radius: continue
                nm = names.get(o) or ''
                ch = ' '.join([nm] + L.chain(par, names, o))
                if re.search(skip, ch, re.I): continue
                if only and not re.search(only, ch, re.I): continue
                mdl = L.model_of(models, par, o)
                if not mdl or mdl.lower() in ('waypt', 'fx_particle'): continue
                Rm = _rot(bh); sc = np.array(scale.get(o, (1, 1, 1)))
                for v in model_polys(mdl):
                    w = (Rm @ (v * sc).T).T + [x, y, z]
                    nrm = np.cross(w[1] - w[0], w[2] - w[0]); L2 = np.linalg.norm(nrm)
                    if L2 < 1e-9: continue
                    nrm /= L2
                    self.polys.append((w, nrm, -float(nrm @ w[0]), 1, -1))

    def view(self, eye, target, fov=60, size=(900, 600), up=(0, 0, 1)):
        """Render from eye looking at target: depth, plane id, normal and polygon kind per pixel."""
        W, H = size
        eye, target = np.array(eye, float), np.array(target, float)
        f = target - eye; f /= np.linalg.norm(f)
        r = np.cross(f, up); r /= np.linalg.norm(r); u = np.cross(r, f)
        k = (W / 2) / math.tan(math.radians(fov) / 2)
        depth = np.full((H, W), np.inf, np.float32); pid = np.zeros((H, W), np.int32)
        nrm = np.zeros((H, W, 3), np.float32); kind = np.zeros((H, W), np.uint8)
        xs = (np.arange(W) - W / 2 + 0.5); ys = (np.arange(H) - H / 2 + 0.5)
        planes = {}
        for i, (v, n, d, kd, tex) in enumerate(self.polys):
            side = n @ eye + d
            if kd != 1 and side < 0: continue              # a wall seen from inside the solid: not visible
            if kd == 1 and side < 0: n, d = -n, -d         # model faces: either side
            rel = v - eye
            cz = rel @ f
            if np.all(cz < 0.5): continue
            if np.any(cz < 0.5): rel = rel[cz >= 0.5]; cz = cz[cz >= 0.5]       # crude near clip
            if len(rel) < 3: continue
            px = W / 2 + k * (rel @ r) / cz; py = H / 2 - k * (rel @ u) / cz
            x0, x1 = int(max(0, np.floor(px.min()))), int(min(W, np.ceil(px.max()) + 1))
            y0, y1 = int(max(0, np.floor(py.min()))), int(min(H, np.ceil(py.max()) + 1))
            if x0 >= x1 or y0 >= y1: continue
            m = np.zeros((y1 - y0, x1 - x0), np.uint8)
            cv2.fillPoly(m, [np.round(np.stack([px - x0, py - y0], 1) * 4).astype(np.int32)], 1, shift=2)
            if not m.any(): continue
            # exact depth along each pixel's ray to the polygon's plane
            gx, gy = np.meshgrid(xs[x0:x1], ys[y0:y1])
            dirs = f[None, None, :] + (gx[..., None] * r[None, None, :] - gy[..., None] * u[None, None, :]) / k
            den = dirs @ n
            with np.errstate(divide='ignore', invalid='ignore'):
                t = -(side) / den
            t = np.where((m > 0) & (t > 0), t, np.inf).astype(np.float32)
            sub = depth[y0:y1, x0:x1]
            win = t < sub
            if not win.any(): continue
            sub[win] = t[win]
            key = (round(n[0], 2), round(n[1], 2), round(n[2], 2), round(d / 2))   # coplanar pieces share one id
            pid[y0:y1, x0:x1][win] = planes.setdefault(key, len(planes) + 1)
            nrm[y0:y1, x0:x1][win] = n
            kind[y0:y1, x0:x1][win] = kd
        return dict(depth=depth, pid=pid, normal=nrm, kind=kind, eye=eye, f=f)


def ink(img, style='hatch', col=(30, 22, 16), light=None, line=2.0, hatch=7, fade=0.0, seed=0, background=0.5, crease=0.97):
    """Buffers -> RGBA drawing (transparent where there is only paper).
    style: line (edges only), hatch (edges + ruled shading), stipple (edges + dots), wash (edges + soft grey)."""
    depth, pid, nrm = img['depth'], img['pid'], img['normal']
    H, W = depth.shape
    hit = np.isfinite(depth)
    # edges: a change of plane, or a jump in depth (one thing in front of another)
    e = np.zeros((H, W), bool)
    for dy, dx in ((0, 1), (1, 0)):
        a, b = pid[:H - dy, :W - dx], pid[dy:, dx:]
        da, db = depth[:H - dy, :W - dx], depth[dy:, dx:]
        jump = np.abs(np.where(np.isfinite(da), da, 1e6) - np.where(np.isfinite(db), db, 1e6)) > 0.06 * np.minimum(np.where(np.isfinite(da), da, 1e6), np.where(np.isfinite(db), db, 1e6))
        crease_ = (a != b) & (np.einsum('ijk,ijk->ij', nrm[:H - dy, :W - dx], nrm[dy:, dx:]) < crease)
        ed = jump | crease_
        e[:H - dy, :W - dx] |= ed
    lines = cv2.dilate(e.astype(np.uint8), np.ones((int(max(1, line)), int(max(1, line))), np.uint8)).astype(np.float32)
    # distance: far things lighter (aerial perspective in ink: thinner, paler)
    dn = np.where(hit, depth, np.nan); far = np.nanpercentile(dn, 95) if hit.any() else 1
    near_w = np.clip(1.15 - np.nan_to_num(dn / far, nan=1.0) * 0.55, 0.35, 1.0)
    if light is None:                                                 # from over the viewer's left shoulder
        f = img['f']; r = np.cross(f, (0, 0, 1)); r /= np.linalg.norm(r); u = np.cross(r, f)
        light = -0.6 * f + 0.6 * u - 0.5 * r
    Lv = np.array(light, float); Lv /= np.linalg.norm(Lv)
    shade = np.clip(np.einsum('ijk,k->ij', nrm, Lv), 0, 1)           # 1 lit .. 0 dark
    dark = np.where(hit, 1 - shade, 0) * near_w
    if (img['kind'] == 2).any() or (img['kind'] == 1).any():          # the subject at full strength, the rest paler
        near_w = near_w * np.where(img['kind'] == 0, background, 1.0)
        dark = dark * np.where(img['kind'] == 0, 0.6, 1.0)
    a = lines * near_w
    if style == 'hatch':
        yy, xx = np.mgrid[0:H, 0:W]
        h1 = ((xx + yy) % hatch) < 1.3
        h2 = ((xx - yy) % hatch) < 1.3
        a = np.maximum(a, (h1 & (dark > 0.5)) * 0.75 * near_w + (h2 & (dark > 0.8)) * 0.75 * near_w)
    elif style == 'stipple':
        rng = np.random.default_rng(seed)
        a = np.maximum(a, (rng.random((H, W)) < dark ** 2 * 0.35) * 0.9)
    elif style == 'wash':
        a = np.maximum(a, cv2.GaussianBlur(dark.astype(np.float32), (0, 0), 1.5) * 0.45)
    if fade:                                                          # the drawing gives out toward its edges
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        rr = np.hypot((xx - W / 2) / (W / 2), (yy - H / 2) / (H / 2))
        a *= np.clip((1 - rr) / fade, 0, 1)
    out = np.zeros((H, W, 4), np.uint8); out[..., :3] = col; out[..., 3] = (np.clip(a, 0, 1) * 255).astype(np.uint8)
    return Image.fromarray(out)


def find_eye(sc, target, dist=(40, 140), heights=(-5, 10, 25), tries=160, size=(160, 110), fov=55, seed=0):
    """A camera spot in open air that sees most of the tagged target walls, not too close and not blocked.
    Returns (eye, score)."""
    rng = np.random.default_rng(seed)
    t = np.array(target, float); best = (None, -1)
    for _ in range(tries):
        a = rng.uniform(0, 2 * math.pi); r = rng.uniform(*dist); h = rng.choice(heights)
        e = t + [r * math.cos(a), r * math.sin(a), h]
        if not in_air(sc.n, e): continue
        img = sc.view(e, t, fov=fov, size=size)
        tg = (img['kind'] == 2)
        if not tg.any(): continue
        cov = tg.mean()                                        # how much of the picture is the target
        open_ = np.isfinite(img['depth']).mean()
        near = np.mean(img['depth'][tg] < 15)                  # pressed up against it: no good
        score = cov * (1 - near) * (0.5 + 0.5 * open_) * min(1, 2.5 * (1 - cov))
        if score > best[1]: best = (e, score)
    return best


def in_air(n, p):
    """True if the point is inside some cell (open air or water), i.e. a camera can stand there."""
    for cl in F.load(n)[0]:
        if np.linalg.norm(np.array(cl['center']) - p) > cl['radius'] + 1: continue
        if all((pp['plane'][0] * p[0] + pp['plane'][1] * p[1] + pp['plane'][2] * p[2] + pp['plane'][3]) >= -0.01 for pp in cl['polys'] if pp['plane']):
            return True
    return False


def subject(sc):
    """A copy of the scene keeping only its subject: tagged walls and objects."""
    import copy
    out = copy.copy(sc); out.polys = [p for p in sc.polys if p[3] in (1, 2)]
    return out


def icon_image(img, style='sketch', size=64, col=(30, 22, 16), tint=(150, 120, 70), seed=0):
    """A rendered subject (view of a scene holding only it) -> a small icon in one of the icon styles:
    sketch (its edges), stamp (solid, its inner edges cut out), symbol (edges in a ring), hatch (ruled
    fill + edges), wash (tinted + edges), seal (pressed into red wax). RGBA, size x size."""
    hit = np.isfinite(img['depth'])
    if not hit.any(): return Image.new('RGBA', (size, size))
    n_, lab, st, _ = cv2.connectedComponentsWithStats(cv2.dilate(hit.astype(np.uint8), np.ones((5, 5), np.uint8)))
    if n_ > 2:                                             # specks apart from the subject: drop them
        big = st[1:, cv2.CC_STAT_AREA].max()
        hit = hit & np.isin(lab, [j for j in range(1, n_) if st[j, cv2.CC_STAT_AREA] >= 0.08 * big])
    edges = np.asarray(ink(img, 'line', col, line=2.0, crease=0.55))[..., 3].astype(np.float32) / 255 * hit
    ys, xs = np.nonzero(hit); y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    sq = max(y1 - y0, x1 - x0); cy, cx = (y0 + y1) // 2, (x0 + x1) // 2
    def crop(a):
        pad = np.zeros((sq + 8, sq + 8), np.float32); hh, ww = a.shape
        ya, xa = cy - sq // 2 - 4, cx - sq // 2 - 4
        sy0, sx0 = max(0, ya), max(0, xa); sy1, sx1 = min(hh, ya + sq + 8), min(ww, xa + sq + 8)
        pad[sy0 - ya:sy1 - ya, sx0 - xa:sx1 - xa] = a[sy0:sy1, sx0:sx1]
        return pad
    inner = 0.8 if style == 'symbol' else 1.0
    S = int(size * inner)
    sil = cv2.resize(crop(hit.astype(np.float32)), (S, S), interpolation=cv2.INTER_AREA)
    ed = cv2.resize(crop(cv2.dilate(edges, np.ones((2, 2), np.uint8))), (S, S), interpolation=cv2.INTER_AREA)
    ed = np.clip(ed * 2.2, 0, 1)
    rgb = np.zeros((S, S, 3), np.float32) + np.array(col, np.float32); a = np.zeros((S, S), np.float32)
    if style in ('sketch', 'symbol'):
        a = ed
    elif style == 'stamp':
        thin = cv2.resize(crop(edges), (S, S), interpolation=cv2.INTER_AREA) > 0.5
        inner_e = thin & (cv2.erode(sil, np.ones((5, 5), np.uint8)) > 0.5)
        a = np.where(inner_e, 0.0, sil)
    elif style == 'hatch':
        yy, xx = np.mgrid[0:S, 0:S]; h1 = (((xx + yy) % 5) < 1.2).astype(np.float32)
        a = np.maximum(ed, sil * h1 * 0.85)
    elif style == 'wash':
        a = np.maximum(ed, cv2.GaussianBlur(sil, (0, 0), 1.5) * 0.4)
        rgb = rgb * ed[..., None] + np.array(tint, np.float32) * (1 - ed[..., None])
    elif style == 'seal':
        wax = np.array((150, 32, 26), np.float32); light = np.minimum(255, wax * 1.45 + 20)
        rr = np.hypot(*(np.mgrid[0:S, 0:S] - S / 2)) / (S / 2)
        blob = (rr < 1.0).astype(np.float32)
        rgb = np.where((np.maximum(sil * 0.85, ed) > 0.4)[..., None], light, wax)
        a = blob
        S2 = S
    out = np.zeros((size, size, 4), np.uint8)
    o = (size - S) // 2
    out[o:o + S, o:o + S, :3] = rgb.clip(0, 255).astype(np.uint8); out[o:o + S, o:o + S, 3] = (np.clip(a, 0, 1) * 255).astype(np.uint8)
    im = Image.fromarray(out)
    if style == 'symbol':
        from PIL import ImageDraw
        ImageDraw.Draw(im).ellipse([1, 1, size - 2, size - 2], outline=tuple(col) + (255,), width=max(2, size // 22))
    return im


def find_vista(sc, floors, tries=150, size=(160, 96), fov=75, seed=0, min_near=25):
    """A wide view across open space. floors: [(x, y, z)] spots that can be stood on. The eye stands over
    one (on the ground or a little above it, as from a ledge), looking toward another 80-300 ft away;
    the view must not be blocked close by, and should hold a lot (many surfaces, near to far).
    Returns (eye, look_at, score)."""
    rng = np.random.default_rng(seed); F_ = np.array(floors, float); best = (None, None, -1)
    for _ in range(tries):
        a = F_[rng.integers(len(F_))]
        e = a + [0, 0, rng.choice([6.0, 15.0, 30.0])]
        d = np.linalg.norm(F_[:, :2] - a[:2], axis=1)
        far = np.nonzero((d > 80) & (d < 300))[0]
        if not len(far) or not in_air(sc.n, e): continue
        tgt = F_[rng.choice(far)] + [0, 0, 8]
        img = sc.view(e, tgt, fov=fov, size=size)
        dd = img['depth']; hit = np.isfinite(dd)
        if hit.mean() < 0.9: continue                     # looking out through a hole in the world
        dv = dd[hit]
        if np.percentile(dv, 15) < min_near: continue       # a wall in the face
        planes = len(np.unique(img['pid'][hit]))
        score = min(np.median(dv), 200) / 200 * min(planes, 250) / 250 * min(np.percentile(dv, 90) - np.percentile(dv, 10), 150) / 150
        if score > best[2]: best = (e, tgt, score)
    return best
