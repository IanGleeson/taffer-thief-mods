"""'You are here' regions for the fragment pages (page 0 of each mission).

The map engine lights the region of the room object Garrett stands in (room property Automap =
page, location; read live each time the map opens). Each room object mostly drawn on our page (ones
vanilla leaves without a location, or vanilla ones we draw better: MIN_TAKEOVER) gets one region: P000RA.BIN (u16 l,t,r,b per region, 552x360 page space), P000Rnnn.dds (4x,
the page crop, tinted like vanilla's lit regions inside the drawn area; opaque) and P000Rnnn.PCX, and
the HERE table in tp_mapfragments.nut that the script applies once the fragment is owned.

How it finds them: runs each m<N>_*.py page script with Panel.mask hooked (the m7 cathedral page
has its own transforms, read after it runs), so it sees which floor polygons went where.

Run with the ComfyUI python (cv2):  python herezones.py [N ...]   (default: every mission)
Writes out/here_<N>.png previews and out/here_sheet.png."""
import sys, os, re, struct, runpy, glob, json
import numpy as np, cv2
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import frag as G
import floors as F
import mapfiles as MF

W, H = G.W, G.H
PKG = os.path.dirname(HERE)
NUT = os.path.join(PKG, 'sq_scripts', 'tp_mapfragments.nut')
MISSIONS = [1, 2, 3, 4, 5, 6, 7, 9, 10, 11, 12, 13, 14, 15, 16, 17]
MIN_DRAWN = 0.4      # an object the vanilla map leaves out gets a region if this share of its floor is drawn on the page
MIN_TAKEOVER = 0.6   # an object vanilla does map moves to our page if this share is drawn (the fragment is the better map there)
SMALL_PX = 90        # drawn area narrower/shorter than this (page px): joins the region around it
TINT = (0.72, 0.86, 1.18)   # vanilla lit regions: page colour times this (fitted on Bafford, Assassins, Undercover)


def area(vs):
    return abs(sum(vs[i][0] * vs[(i + 1) % len(vs)][1] - vs[(i + 1) % len(vs)][0] * vs[i][1] for i in range(len(vs)))) / 2


def drawn_polys(n):
    """[(transform id, poly, transform fn)] for every floor polygon the page script drew."""
    rec = []
    if n == 7:
        g = runpy.run_path(os.path.join(HERE, 'm7_cathedral.py'), run_name='m7')
        for p in g['main'] + g['gall']: rec.append(('main', p, g['T']))
        for p in g['crypt']: rec.append(('crypt', p, g['TC']))
        return rec
    orig = G.Panel.mask
    def hooked(self, polys, close=5, clip=True):
        ps = polys
        if clip:
            u0, v0, u1, v1 = self.rect
            ps = [p for p in polys if all(u0 - 5 <= self.T(v)[0] <= u1 + 5 and v0 - 5 <= self.T(v)[1] <= v1 + 5 for v in p['verts'])]
        for p in ps: rec.append((id(self), p, self.T))
        return orig(self, polys, close, clip)
    G.Panel.mask = hooked
    try:
        script = glob.glob(os.path.join(HERE, 'm%d_*.py' % n))[0]
        runpy.run_path(script, run_name='m%d' % n)
    finally:
        G.Panel.mask = orig
    return rec


def regions(n):
    """Regions for page 0: [{name, objs [(oid, name, vanilla (page, loc) or None, share)], mask, drawn}].
    Objects vanilla groups under one location stay one region (its designers' areas); objects
    vanilla leaves out are one region each; small ones (trigger rooms...) join the nearest region."""
    cells, rooms, names, par, lookup = F.load(n)
    total = {}
    for p in F.floor_polys(n):
        if p['room'] is not None and p['medium'] == 1:
            total[p['room']] = total.get(p['room'], 0) + area(p['verts'])
    per = {}            # oid -> {poly id: [poly, {tid: T}]}
    for tid, p, T in drawn_polys(n):
        if p['room'] is None or p['medium'] != 1: continue
        per.setdefault(p['room'], {}).setdefault(id(p), [p, {}])[1][tid] = T
    groups, skipped = {}, []
    for oid, ps in per.items():
        drawn = sum(area(p['verts']) for p, _ in ps.values())
        share = min(1.0, drawn / total[oid]) if total.get(oid) else 0
        vanilla = lookup(oid)
        if share < (MIN_TAKEOVER if vanilla else MIN_DRAWN):
            skipped.append((oid, names.get(oid, '?'), round(share, 2), vanilla)); continue
        g = groups.setdefault(('v',) + tuple(vanilla) if vanilla else ('o', oid), dict(objs=[], polys=[], drawn=0))
        g['objs'].append((oid, names.get(oid, '?'), vanilla, round(share, 2), drawn))
        g['polys'] += list(ps.values()); g['drawn'] += drawn
    out = []
    for g in groups.values():
        # the transform (panel) that holds most of the group: its picture is the lit one
        by = {}
        for p, ts in g['polys']:
            for t in ts: by[t] = by.get(t, 0) + area(p['verts'])
        tid = max(by, key=by.get)
        m = np.zeros((H, W), np.uint8)
        for p, ts in g['polys']:
            if tid in ts: cv2.fillPoly(m, [np.array([ts[tid](v) for v in p['verts']], np.int32)], 255)
        if not m.any(): continue
        m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
        g['objs'].sort(key=lambda o: -o[4])
        out.append(dict(name=g['objs'][0][1], objs=[o[:4] for o in g['objs']], mask=m, drawn=g['drawn']))
    def extent(r):
        ys, xs = np.nonzero(r['mask']); return max(np.ptp(ys), np.ptp(xs))
    big = [r for r in out if extent(r) >= SMALL_PX] or sorted(out, key=lambda r: -r['drawn'])[:1]
    for r in out:
        if r in big: continue
        ys, xs = np.nonzero(r['mask']); cy, cx = ys.mean(), xs.mean()
        def dist(b):
            by_, bx = np.nonzero(b['mask']); return np.min((by_ - cy) ** 2 + (bx - cx) ** 2)
        host = min(big, key=dist)
        host['objs'] += r['objs']; host['mask'] = host['mask'] | r['mask']
    big.sort(key=lambda r: (np.nonzero(r['mask'])[0].mean() // 300, np.nonzero(r['mask'])[1].mean()))
    return big, skipped


def write(n, regs):
    """Region files into intrface/miss<N>/english (replacing the 1x1 dummy) + a preview."""
    d = os.path.join(PKG, 'intrface', 'miss%d' % n, 'english')
    for f in glob.glob(os.path.join(d, 'P000R*.*')): os.remove(f)
    page = Image.open(os.path.join(HERE, 'pages', 'm7_frag_A.png' if n == 7 else 'm%d_frag.png' % n)).convert('RGB')
    pa = np.asarray(page, np.float32)
    lit = np.clip(pa * np.array(TINT, np.float32), 0, 255).astype(np.uint8)
    rects = []
    prev = page.copy(); dr = ImageDraw.Draw(prev)
    for i, r in enumerate(regs):
        m = cv2.dilate(r['mask'], np.ones((15, 15), np.uint8))
        ys, xs = np.nonzero(m)
        l, t = max(0, xs.min() // 4 - 1), max(0, ys.min() // 4 - 1)
        rr, b = min(552, xs.max() // 4 + 2), min(360, ys.max() // 4 + 2)
        rects.append((l, t, rr, b))
        # opaque like vanilla's (the engine draws transparent pixels white): lit inside the drawn
        # area, the plain page around it
        k = cv2.GaussianBlur(m[t * 4:b * 4, l * 4:rr * 4], (0, 0), 4).astype(np.float32)[..., None] / 255
        img = Image.fromarray((lit[t * 4:b * 4, l * 4:rr * 4] * k + pa[t * 4:b * 4, l * 4:rr * 4] * (1 - k)).astype(np.uint8))
        MF.dds_mipped(img, os.path.join(d, 'P000R%03d.dds' % i), 'DXT1')
        MF.pcx(img, os.path.join(d, 'P000R%03d.PCX' % i), size=(rr - l, b - t))
        prev.paste(img, (l * 4, t * 4))
        dr.rectangle((l * 4, t * 4, rr * 4, b * 4), outline=(200, 0, 0), width=4)
        dr.text((l * 4 + 10, t * 4 + 6), '%d %s' % (i, r['name']), fill=(200, 0, 0), font_size=40)
    open(os.path.join(d, 'P000RA.BIN'), 'wb').write(b''.join(struct.pack('<4H', *q) for q in rects))
    os.makedirs(os.path.join(HERE, 'out'), exist_ok=True)
    prev.resize((1104, 720)).save(os.path.join(HERE, 'out', 'here_%d.png' % n))
    return rects


def write_table(table):
    raw = open(NUT, encoding='utf-8', newline='').read()
    eol = '\r\n' if '\r\n' in raw else '\n'          # keep the file's own line endings
    src = raw.replace('\r\n', '\n')
    lines = []
    for n in sorted(table):
        if not table[n]: continue
        items = ', '.join('[%d, "%s", %d]' % e for e in table[n])
        lines.append('        miss%d = [%s]' % (n, items))
    a, b = src.index('//@@HERE\n') + len('//@@HERE\n'), src.index('        //@@END HERE')
    src = src[:a] + '\n'.join(lines) + ('\n' if lines else '') + src[b:]
    open(NUT, 'w', encoding='utf-8', newline='').write(src.replace('\n', eol))


if __name__ == '__main__':
    todo = [int(a) for a in sys.argv[1:]] or MISSIONS
    old = open(NUT, encoding='utf-8').read()
    table = {}
    for m in re.finditer(r'miss(\d+) = \[(.*)\]', old[old.index('//@@HERE'):old.index('//@@END HERE')]):
        table[int(m.group(1))] = [(int(a), b, int(c)) for a, b, c in re.findall(r'\[(\d+), "([^"]*)", (\d+)\]', m.group(2))]
    report = {}
    for n in todo:
        regs, skipped = regions(n)
        table[n] = []
        if regs:
            rects = write(n, regs)
            for i, r in enumerate(regs):
                for o in r['objs']: table[n].append((o[0], o[1], i))
        report[n] = dict(regions=[dict(loc=i, name=r['name'], objs=r['objs']) for i, r in enumerate(regs)],
                         skipped=skipped)
        print('miss%d: %d regions | skipped %s' % (n, len(regs), skipped), flush=True)
        for i, r in enumerate(regs): print('   %d %s' % (i, [(o[1], o[2], o[3]) for o in r['objs']]), flush=True)
    write_table(table)
    json.dump(report, open(os.path.join(HERE, 'out', 'here_report.json'), 'w'), indent=1, default=str)
    shots = sorted(glob.glob(os.path.join(HERE, 'out', 'here_*.png')), key=lambda f: int(re.findall(r'here_(\d+)', f)[0]) if re.findall(r'here_(\d+)', f) else 99)
    shots = [s for s in shots if re.search(r'here_\d+\.png$', s)]
    if shots:
        cols = 4; tw, th = 552, 360
        sheet = Image.new('RGB', (cols * tw, ((len(shots) + cols - 1) // cols) * th), 'white')
        for i, s in enumerate(shots):
            sheet.paste(Image.open(s).resize((tw, th)), ((i % cols) * tw, (i // cols) * th))
        sheet.save(os.path.join(HERE, 'out', 'here_sheet.png'))
