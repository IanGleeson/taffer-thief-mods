import sys, re, math, json, collections; sys.path.insert(0, '.')
from mbscan_lib import *
MISS = {2: 'Bafford', 5: 'Assassins', 6: 'Sword', 7: 'Haunted Cathedral', 15: 'Thieves Guild', 16: 'Mage Towers', 17: 'Song of Caverns'}
SURF = {'table', 'FancyTable', 'LeavedTable', 'CabinetTable', 'RamirezDesk', 'MageTable', 'Cabinet', 'PPlatPedestal', 'Keeper Tabletop'}
BW, BD = 1.6, 0.8            # music box footprint (long side along y in its own frame)
out = {}
for n, title in MISS.items():
    c, names, models, par, pos, scale = mission(n)
    objs = []
    for o, (x, y, z, bh) in pos.items():
        if o <= 0: continue
        m = model_of(models, par, o)
        bb = model_bbox(m) if m else None
        sc = scale.get(o, (1, 1, 1))
        objs.append((o, x, y, z, bh, m, bb, sc))
    res = []
    for o, x, y, z, bh, m, bb, sc in objs:
        ch = chain(par, names, o)
        if not ch or ch[0] not in SURF or not bb: continue
        if bh[0] or bh[1]: continue                              # tilted
        h = bh[2] * 2 * math.pi / 65536
        (x0, y0, z0), (x1, y1, z1) = bb
        x0, x1, y0, y1 = x0 * sc[0], x1 * sc[0], y0 * sc[1], y1 * sc[1]
        top = z + z1 * sc[2]
        ch_, sh_ = math.cos(h), math.sin(h)
        # clutter in the table's local frame
        clutter = []
        for o2, X, Y, Z, bh2, m2, bb2, sc2 in objs:
            if o2 == o: continue
            dx, dy = X - x, Y - y
            lx, ly = dx * ch_ + dy * sh_, -dx * sh_ + dy * ch_
            if x0 - 0.5 < lx < x1 + 0.5 and y0 - 0.5 < ly < y1 + 0.5 and top - 0.6 < Z < top + 4:
                r = 0.3
                if bb2: r = max(0.2, 0.5 * math.hypot((bb2[1][0] - bb2[0][0]) * sc2[0], (bb2[1][1] - bb2[0][1]) * sc2[1]))
                clutter.append((lx, ly, min(r, 1.5), names.get(par.get(o2, 0), '?')))
        # search a clear spot: box long side along the table's long side
        long_x = (x1 - x0) >= (y1 - y0)
        hw, hd = (BW / 2, BD / 2) if long_x else (BD / 2, BW / 2)   # half sizes along local x / y
        best = None
        for i in range(21):
            for j in range(21):
                cx = x0 + hw + 0.05 + (x1 - x0 - 2 * hw - 0.1) * i / 20
                cy = y0 + hd + 0.05 + (y1 - y0 - 2 * hd - 0.1) * j / 20
                if x1 - x0 < 2 * hw + 0.1 or y1 - y0 < 2 * hd + 0.1: continue
                clear = min([max(abs(cx - lx) - hw, abs(cy - ly) - hd) - r for lx, ly, r, _ in clutter] + [9])
                if best is None or clear > best[0]: best = (clear, cx, cy)
        if not best or best[0] < 0.15: 
            res.append({'obj': o, 'arch': ch[0], 'ok': False, 'clutter': len(clutter)}); continue
        _, cx, cy = best
        wx, wy = x + cx * ch_ - cy * sh_, y + cx * sh_ + cy * ch_
        heading = math.degrees(h) + (0 if long_x else 90)      # box long side (its y) along the table's long side
        res.append({'obj': o, 'arch': ch[0], 'ok': True, 'pos': [round(wx, 2), round(wy, 2), round(top, 3)],
                    'heading': round(heading % 360, 1), 'clear': round(best[0], 2),
                    'size': [round(x1 - x0, 1), round(y1 - y0, 1)], 'clutter': [cl[3] for cl in clutter]})
    out[n] = res
    ok = [r for r in res if r['ok']]
    print(n, title, 'surfaces', len(res), 'clear', len(ok))
json.dump(out, open('mbspots.json', 'w'), indent=1)
